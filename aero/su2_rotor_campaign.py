"""SU2 2D URANS reference cases for the lifting-line adequacy check at high chord/radius.

Preregistration: output/su2_rotor2d/20261120/PREREGISTRATION.md
Usage: python -m aero.su2_rotor_campaign probe <case> <steps>
       python -m aero.su2_rotor_campaign run [workers]
       python -m aero.su2_rotor_campaign evaluate
"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from aero import su2_rotor2d as s2

OUTPUT = Path('output/su2_rotor2d/20261120')
RE = 3.6e5
REVS = 10
TARGET = {'c_over_r': .8, 'pitch_deg': 12.8}   # helical mid-height section: c/R ~0.8, QC pitch LE-out ~12.8 deg
CONTROL = {'c_over_r': .28, 'pitch_deg': 0.}   # UNH-RVAT-like straight rotor where QBlade matched measurements
MESHES = {'base': {'rotor_size': .12, 'surface_n': 160}, 'fine': {'rotor_size': .08, 'surface_n': 240}}

CASES = {}
for t in (1.0, 1.5, 2.0):
    CASES[f'target_tsr{t:.1f}'] = {**TARGET, 'tsr': t, 'dphi': 2., 'mesh': 'base'}
for t in (1.5, 2.0):
    CASES[f'control_tsr{t:.1f}'] = {**CONTROL, 'tsr': t, 'dphi': 2., 'mesh': 'base'}
CASES['target_tsr1.5_dphi1'] = {**TARGET, 'tsr': 1.5, 'dphi': 1., 'mesh': 'base'}
CASES['target_tsr1.5_fine'] = {**TARGET, 'tsr': 1.5, 'dphi': 2., 'mesh': 'fine'}


def mesh_folder(spec):
    return OUTPUT/'meshes'/f"cR{spec['c_over_r']:.2f}_p{spec['pitch_deg']:g}_{spec['mesh']}"


def ensure_mesh(spec):
    folder = mesh_folder(spec)
    if not (folder/'mesh.su2').exists():
        s2.build_mesh(folder, 1/spec['c_over_r'], spec['pitch_deg'], **MESHES[spec['mesh']])
    return folder


def prepare(name, revolutions=REVS, folder=None):
    spec = CASES[name]
    mesh = ensure_mesh(spec)
    folder = Path(folder or OUTPUT/'cases'/name)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(mesh/'mesh.su2', folder/'mesh.su2')
    case = s2.write_config(folder, 1/spec['c_over_r'], spec['tsr'], RE, dphi_deg=spec['dphi'],
                           revolutions=revolutions, inner_iter=20, cfl=100.)
    case.update({'name': name, 'spec': spec, 'mesh_report': json.loads((mesh/'mesh_report.json').read_text())})
    (folder/'case.json').write_text(json.dumps(case, indent=1)+'\n')
    return folder


def run_one(name, threads=8):
    folder = OUTPUT/'cases'/name
    if (folder/'done.json').exists():
        return json.loads((folder/'done.json').read_text())
    prepare(name)
    status = s2.run(folder, threads=threads)
    for f in folder.glob('restart_flow*.dat'):
        f.unlink()
    (folder/'mesh.su2').unlink(missing_ok=True)
    (folder/'done.json').write_text(json.dumps(status, indent=1)+'\n')
    print({'case': name, **status}, flush=True)
    return status


def campaign(workers=2):
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run_one, CASES))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'probe':
        name, steps = sys.argv[2], int(sys.argv[3])
        spec = CASES[name]
        folder = prepare(name, revolutions=steps*spec['dphi']/360, folder=OUTPUT.parent/'probe'/name)
        status = s2.run(folder, threads=8)
        rows = (folder/'history.csv').read_text().splitlines()
        print(status, 'cells', json.loads((folder/'case.json').read_text())['mesh_report']['cells'],
              'rows', len(rows)-1, 'last rms[Rho]', rows[-1].split(',')[4].strip())
        shutil.rmtree(folder)
    elif cmd == 'run':
        campaign(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
