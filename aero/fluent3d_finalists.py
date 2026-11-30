"""Fluent runs of the A9 finalists on any of the three PCs (plans/SCREEN_AND_CONFIRM.md A15, A16).

Each PC runs the designs it is given: blades only, TSR 1.25 and 1.5, same pipeline and settings as the baseline GPU runs,
with full-simulation videos of five views (wind top, side, angled; pressure; vortices), a frame every 10 degrees. Other PCs first rerun the
baseline at TSR 1.25 as a cross-PC reference check. Small result files (status, torque) are committed and pushed after
each run; videos, frames and Fluent case/data files stay on the PC that made them.

  python -m aero.fluent3d_finalists check                                  # environment check on this PC
  python -m aero.fluent3d_finalists run --label <pc> --designs <n> ... [--reference]
Machine-specific paths can be set with the environment variables FLUENT_EXE and GMSH_DIR.
"""
import argparse
import json
import platform
import shutil
import subprocess
from pathlib import Path

import numpy as np

from aero import fluent3d_queue as fq
from aero import rotor3d_geometry as rg

ROOT = fq.ROOT
D = ROOT/'output/rotor_validation/finalists'
LIST = D/'finalists.json'
BASE_SRC = ROOT/'output/aero_foundation/20261109/accepted_sections/doe1105base.json'
BASE_REF = ROOT/'output/rotor_validation/20261121/fluent3d/runs/doe1105base_tsr1.25_gpu/status.json'
TSRS = (1.25, 1.5)
REF_TOL = .005                     # A16: cross-PC reference tolerance on Cp (a choice, about half the 0.01 decision margin)


def check():
    from aero.su2_rotor2d import GMSH_DIR
    rep = {'python': platform.python_version(), 'fluent_exe': fq.FLUENT, 'fluent_found': Path(fq.FLUENT).exists(),
           'gmsh_dir': str(GMSH_DIR), 'gmsh_found': Path(GMSH_DIR).exists()}
    try:
        import ansys.fluent.core as pf
        rep['pyfluent'] = pf.__version__
    except Exception as e:
        rep['pyfluent'] = f'missing: {e}'
    try:
        rep['gpu'] = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'],
                                    capture_output=True, text=True).stdout.strip() or 'none found'
    except Exception:
        rep['gpu'] = 'nvidia-smi not available (the GPU solver needs an NVIDIA GPU)'
    rep['finalist_list'] = str(LIST) if LIST.exists() else 'not yet written (made after the optimisation)'
    rep['ok'] = rep['fluent_found'] and rep['gmsh_found'] and not str(rep['pyfluent']).startswith('missing')
    print(json.dumps(rep, indent=1))
    return rep


def git_push(paths, msg):
    subprocess.run(['git', 'add', *map(str, paths)], cwd=ROOT)
    if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode == 0:
        return
    subprocess.run(['git', 'commit', '-q', '-m', msg], cwd=ROOT)
    for _ in range(6):
        if subprocess.run(['git', 'push', '-q', 'origin', 'HEAD'], cwd=ROOT).returncode == 0:
            return
        subprocess.run(['git', 'pull', '--rebase', '-q'], cwd=ROOT)
    print('WARNING: push failed; results are committed locally', flush=True)


def prepare_design(name, sections_src, folder):
    """Point the shared queue functions at `folder`, copy the sections, build the domain, mesh and prepare."""
    fq.D, fq.SECTIONS, fq.STATUS = folder, folder/'sections', folder/'queue_status.json'
    rg.SECTIONS = fq.SECTIONS
    fq.SECTIONS.mkdir(parents=True, exist_ok=True)
    (folder/'runs').mkdir(exist_ok=True)
    if not (fq.SECTIONS/f'{name}.json').exists():
        shutil.copyfile(sections_src, fq.SECTIONS/f'{name}.json')
    step = folder/'geometry'/f'{name}_domain_sharp.step'
    if not step.exists():
        step.parent.mkdir(parents=True, exist_ok=True)
        R, H, chord = fq.dims(name)
        rg.build_domain(rg.design_blades(name, sharp=True), str(step), R, H, chord, sharp=True)
    case = folder/f'solve_{name}'/f'{name}.cas.h5'
    if case.exists() and fq.mesh_ok(case):           # already prepared: never remake the mesh of a finished case
        return case
    try:
        msh, size = fq.mesh(name)
    except RuntimeError as e:
        # A20 (2026-11-29): the smooth loft through 17 sections can overshoot near a blade end so the two blade sides
        # cross just ahead of the sharp trailing edge (N2_ripple). Fluent then fails at every size. Rebuild that design
        # with a ruled loft between the same sections (no overshoot) and mesh again. Recorded in queue_status.json.
        meta = step.with_suffix('.json')
        if meta.exists() and json.loads(meta.read_text()).get('loft') == 'ruled':
            raise
        fq.log(**{f'loft_{name}': f'smooth loft failed to mesh ({e}); rebuilding with a ruled loft (A20)'})
        step.rename(step.with_name(step.stem+'.smooth.step'))
        R, H, chord = fq.dims(name)
        rg.build_domain(rg.design_blades(name, sharp=True), str(step), R, H, chord, sharp=True, ruled=True)
        msh, size = fq.mesh(name)
        fq.log(**{f'loft_{name}': 'ruled (A20)'})
    fq.log(**{f'mesh_used_{name}': f'{size} mm'})
    return fq.prepare(name, msh)


def result(folder, name, tsr):
    ok, why = fq.complete(folder/f'runs/{name}_tsr{tsr}_gpu')
    if not ok:
        return {'complete': False, 'why': why}
    s = json.loads((folder/f'runs/{name}_tsr{tsr}_gpu/status.json').read_text())
    return {'complete': True, 'settled': s.get('settled'), 'cp': s['cp_last3'],
            'ripple': float(np.mean(s['ripple_dcq_per_rev'][-3:]))}


def run(label, designs, reference, video=True):
    fq.VIDEO_ARGS = ('videofull',) if video else ()  # A16b: frames of all five views through the whole run
    out = {}
    if reference:
        folder = D/f'reference_{label}'
        case = prepare_design('doe1105base', BASE_SRC, folder)
        fq.run('doe1105base', case, 1.25)
        r = result(folder, 'doe1105base', 1.25)
        ref = json.loads(BASE_REF.read_text())['cp_last3']
        r.update(main_pc_cp=ref, difference=(r['cp']-ref) if r['complete'] else None,
                 within_tolerance=bool(r['complete'] and abs(r['cp']-ref) <= REF_TOL), tolerance=REF_TOL)
        if r['complete'] and not r['within_tolerance'] and designs:   # A16: own baseline (not in a reference-only run)
            fq.run('doe1105base', case, 1.5)
            r['own_baseline_1.5'] = result(folder, 'doe1105base', 1.5)
        out['reference'] = r
        (folder/'reference_check.json').write_text(json.dumps(r, indent=1)+'\n')
        git_push([folder/'reference_check.json', folder/'runs'], f'finalists: {label} cross-PC reference check')
        print(json.dumps({'reference': r}), flush=True)
    finals = {f['name']: f for f in json.loads(LIST.read_text())['finalists']}
    for name in designs:
        f = finals[name]
        folder = D/name
        case = prepare_design(name, ROOT/f['sections'], folder)
        for t in TSRS:
            fq.run(name, case, t)
            out[f'{name} {t}'] = result(folder, name, t)
            keep = [p for p in (folder/f'runs/{name}_tsr{t}_gpu').glob('*') if p.suffix in ('.json', '.out')]
            git_push(keep+[folder/'queue_status.json'], f'finalists: {label} {name} TSR {t}')
            print(json.dumps({f'{name} {t}': out[f'{name} {t}']}), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('check', 'run'))
    ap.add_argument('--label'); ap.add_argument('--designs', nargs='*', default=[]); ap.add_argument('--reference', action='store_true')
    ap.add_argument('--no-video', action='store_true', help='skip the full-run videos (saves about 3-4 h per run)')
    a = ap.parse_args()
    if a.cmd == 'check':
        check()
    else:
        if not a.label:
            ap.error('--label required')
        run(a.label, a.designs, a.reference, video=not a.no_video)


if __name__ == '__main__':
    main()
