"""Unattended queue for amendment C (fluent3d/PREREGISTRATION_C.md).

1. Wait until the running Cheng mesh-B run has saved revolution 3, then stop Fluent.
2. Mesh baseline, C02 and C08 (6 mm blades, 1.5 mm x 6 prisms; 7 then 8 mm if over the cell cap).
3. Prepare each case (U = 6 m/s).
4. Run 3 revolutions per point: all designs at TSR 1.25, then all at 1.5 (amendment A2).
5. After Cheng and after each design run: flow pictures (aero/fluent3d_pictures.py, visualisation only).
6. After the Cheng pictures: GPU-vs-CPU test (PREREGISTRATION_D_gpu.md); it only records, the queue stays on CPU.
Each Fluent session is started with a visible window and closed before the next (one licence session).
Progress: output/rotor_validation/20261121/fluent3d/queue_status.json. Resumable: finished steps are skipped.
Usage: python -m aero.fluent3d_queue
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT/'output/rotor_validation/20261121/fluent3d'
FLUENT = __import__('os').environ.get('FLUENT_EXE', r'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe')
SECTIONS = ROOT/'output/aero_foundation/20261109/accepted_sections'
DESIGNS = ('doe1105base', 'doe1105c02', 'doe1105c08')
TSRS = (1.25, 1.5)                    # amendment A2 (plans/SCREEN_AND_CONFIRM.md): TSR limited to 1.5
U = 6.0
STATUS = D/'queue_status.json'


def log(**kw):
    st = json.loads(STATUS.read_text()) if STATUS.exists() else {}
    st.update(kw, updated=time.strftime('%Y-%m-%d %H:%M:%S'))
    STATUS.write_text(json.dumps(st, indent=1)+'\n')
    print(json.dumps(kw), flush=True)


_SYS32 = Path(os.environ.get('SystemRoot', r'C:\Windows'))/'System32'


def _exe(name, *fallback):
    """Full path of a Windows system tool: on PATH if found, else its standard System32 location (some shells
    started by automation tools have no System32 on PATH)."""
    return shutil.which(name) or str(_SYS32.joinpath(*fallback))


POWERSHELL = _exe('powershell', 'WindowsPowerShell', 'v1.0', 'powershell.exe')
TASKKILL = _exe('taskkill', 'taskkill.exe')


def _procs(name):
    """[(pid, command line)] of running processes with this image name."""
    ps = f"Get-CimInstance Win32_Process -Filter \"Name='{name}'\" | Select-Object ProcessId,CommandLine | ConvertTo-Json"
    out = subprocess.run([POWERSHELL, '-NoProfile', '-Command', ps], capture_output=True, text=True).stdout.strip()
    if not out:
        return []
    rows = json.loads(out)
    rows = rows if isinstance(rows, list) else [rows]
    return [(r['ProcessId'], r.get('CommandLine') or '') for r in rows]


def kill_fluent(folder):
    """Stop only the Fluent session whose server-info file is in `folder` (its cortex process and all children).
    Leftover solver/MPI processes are removed only when no Fluent session at all is left running."""
    si = str((Path(folder)/'server_info.txt').resolve()).lower()
    for pid, cmd in _procs('cx2610.exe'):
        if si in cmd.lower():
            subprocess.run([TASKKILL, '/F', '/T', '/PID', str(pid)], capture_output=True)
    time.sleep(5)
    if not _procs('cx2610.exe'):
        for exe in ('fluent.exe', 'fl_mpi2610.exe', 'hydra_pmi_proxy.exe'):
            subprocess.run([TASKKILL, '/F', '/IM', exe], capture_output=True)
        time.sleep(3)


def start_fluent(folder, meshing=False, gpu=False):
    kill_fluent(folder)
    for _ in range(60):                 # another session (not ours) still running: wait, never kill it
        if not _procs('cx2610.exe'):
            break
        time.sleep(10)
    else:
        raise RuntimeError('another Fluent session is still running; not starting a second one')
    folder.mkdir(parents=True, exist_ok=True)
    si = folder/'server_info.txt'
    si.unlink(missing_ok=True)
    args = [FLUENT, '3ddp'] + (['-meshing'] if meshing else []) + (['-gpu'] if gpu else ['-t4']) + [f'-sifile={si}']
    subprocess.Popen(args, cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(180):
        if si.exists():
            time.sleep(20)
            return
        time.sleep(2)
    raise RuntimeError(f'Fluent did not start in {folder}')


def py(*args, logfile):
    with open(logfile, 'w') as f:
        return subprocess.run([sys.executable, '-m', *args], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode


def dims(name):
    d = json.loads((SECTIONS/f'{name}.json').read_text())
    return d['reference_geometry']['radius_m'], d['active_blade_height_m'], max(s['shape']['chord_m'] for s in d['stations'])


def wait_cheng(revs=3):
    status = D/'runs/chengB6_tsr1.46_d2/status.json'
    while True:
        if status.exists() and json.loads(status.read_text()).get('revs_done', 0) >= revs:
            break
        time.sleep(60)
    time.sleep(30)
    kill_fluent(D/'solve_cheng_B')
    for pid, cmd in _procs('python.exe'):          # only the Cheng campaign driver
        if 'fluent3d_campaign' in cmd and 'chengB6_tsr1.46_d2' in cmd:
            subprocess.run([TASKKILL, '/F', '/PID', str(pid)], capture_output=True)
    log(cheng='stopped after revolution 3', cheng_cp=json.loads(status.read_text())['cp_per_rev'])


HDF5_SIGNATURE = bytes([0x89]) + b'HDF' + bytes([13, 10, 26, 10])


def wait_stable(path, checks=3, every=5, timeout=900):
    """Wait until a file's size has stopped changing (Fluent can still be writing after a script returns)."""
    last, same, t0 = -1, 0, time.time()
    while time.time()-t0 < timeout:
        n = path.stat().st_size if path.exists() else -1
        same = same+1 if n == last and n > 0 else 0
        if same >= checks:
            return n
        last = n
        time.sleep(every)
    return path.stat().st_size if path.exists() else -1


def mesh_ok(path):
    """Integrity check of a .msh.h5 / .cas.h5 without h5py: HDF5 signature at offset 0, and the end-of-file address
    stored in the HDF5 superblock is not beyond the real file size. A file cut off mid-write fails the second test
    (Fluent then reports 'bad object header version number' when it reads it)."""
    try:
        size = path.stat().st_size
        with open(path, 'rb') as f:
            head = f.read(64)
    except OSError:
        return False
    if head[:8] != HDF5_SIGNATURE or size < 1_000_000:
        return False
    if path.name.endswith('.msh.h5'):    # the mesh script writes <mesh>.ok only after Fluent survived the write
        okf = path.with_name(path.name+'.ok')
        try:
            if json.loads(okf.read_text()).get('bytes') != size:
                return False
        except (OSError, ValueError):
            return False
    ver = head[8]
    if ver in (0, 1):                    # superblock v0/v1: offset size at byte 13, EOF address after base and free-space
        so = head[13]
        at = 24 + (4 if ver == 1 else 0) + 2*so
    elif ver in (2, 3):                  # superblock v2/v3: offset size at byte 9, EOF address after base and extension
        so = head[9]
        at = 12 + 2*so
    else:
        return False
    eof = int.from_bytes(head[at:at+so], 'little')
    return 0 < eof <= size


def set_aside(path):
    bad = path.with_name(path.name+f'.bad{int(time.time())}')
    path.rename(bad)
    for extra in ('.ok', '.zones.json'):
        e = path.with_name(path.name+extra)
        if e.exists():
            e.rename(bad.with_name(bad.name+extra))
    log(**{f'set_aside_{path.name}': bad.name})
    return bad


def mesh(name):
    R, H, chord = dims(name)
    folder = D/f'mesh_{name}'
    for size in (6, 7, 8):              # restart: reuse any mesh already made, never retry a size that failed
        f = folder/f'{name}_B{size}.msh.h5'
        if f.exists():
            if mesh_ok(f):
                return f, size
            set_aside(f)                # damaged file: remake it instead of handing it to the solver
    for size in (6, 7, 8):
        out = folder/f'{name}_B{size}.msh.h5'
        start_fluent(folder, meshing=True)
        rc = py('aero.fluent3d_mesh', str(folder), str(D/f'geometry/{name}_domain_sharp.step'), str(R), str(H), str(chord),
                str(size), str(out), 'sharp', 'interface=30', 'max=1600', 'min=1.5', 'layers=6', 'fh=1.5', 'growth=1.3',
                logfile=folder/f'mesh_B{size}.log')
        if out.exists():
            wait_stable(out)            # never kill Fluent while it is still writing the mesh
        for _ in range(60):             # the script closes Fluent itself; give it time before forcing it
            if not _procs('cx2610.exe'):
                break
            time.sleep(5)
        kill_fluent(folder)
        good = out.exists() and mesh_ok(out)
        log(**{f'mesh_{name}_{size}mm': 'ok' if good else (f'damaged file, set aside' if out.exists() else f'failed rc={rc}')})
        if good:
            return out, size
        if out.exists():
            set_aside(out)
    raise RuntimeError(f'no mesh under the cap for {name}')


def prepare(name, msh):
    R, _, _ = dims(name)
    folder = D/f'solve_{name}'
    case = folder/f'{name}.cas.h5'
    if case.exists():
        return case
    start_fluent(folder)
    rc = py('aero.fluent3d_prepare', str(folder), str(msh), str(case), str(U), str(R), str(TSRS[0]), logfile=folder/'prepare.log')
    if case.exists():
        wait_stable(case)
    kill_fluent(folder)
    if not case.exists():
        logtxt = (folder/'prepare.log').read_text(errors='ignore') if (folder/'prepare.log').exists() else ''
        if 'bad object header' in logtxt.lower() and Path(msh).exists():
            set_aside(Path(msh))        # the next start remakes the mesh instead of reading the damaged one again
        raise RuntimeError(f'prepare failed for {name} rc={rc}')
    log(**{f'prepared_{name}': str(case.relative_to(ROOT))})
    return case


def pictures(label, folder, run_out, R, H, chord, tsr, u):
    """User request: flow pictures after each run (visualisation only). Never blocks the queue for long."""
    pdir = run_out/'pictures'
    if (pdir/'pictures.json').exists() or not (run_out/'latest.cas.h5').exists():
        return
    start_fluent(folder)
    try:
        with open(run_out/'pictures.log', 'w') as f:
            subprocess.run([sys.executable, '-m', 'aero.fluent3d_pictures', str(folder), str(run_out/'latest.cas.h5'),
                            str(pdir), str(R), str(H), str(chord), str(tsr), str(u)],
                           cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=1800)
    except subprocess.TimeoutExpired:
        pass
    kill_fluent(folder)
    p = pdir/'pictures.json'
    log(**{f'pictures_{label}': json.loads(p.read_text())['pictures'] if p.exists() else 'failed or timed out'})


def gpu_bench(steps=20):
    """PREREGISTRATION_D_gpu.md: same Cheng state, same settings, 20 steps on the GPU solver then on the CPU solver."""
    b = D/'gpu_bench'
    if (b/'result.json').exists():
        return
    src = D/'runs/chengB6_tsr1.46_d2/latest.cas.h5'
    if not src.exists():
        log(gpu_bench='skipped: no saved Cheng state'); return
    args = [str(src), None, '9.12', '.21', '.54', '1.46', '2', str(steps)]
    res = {}
    for label, gpu in (('gpu', True), ('cpu', False)):
        folder, rj = b/f'server_{label}', b/f'{label}.json'
        try:
            start_fluent(folder, gpu=gpu)
            with open(b/f'{label}.log', 'w') as f:
                subprocess.run([sys.executable, '-m', 'aero.fluent3d_gpu_bench', str(folder), args[0], str(rj), *args[2:], label],
                               cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=3600)
        except Exception as e:
            rj.write_text(json.dumps({'label': label, 'ok': False, 'error': f'{type(e).__name__}: {e}'})+'\n')
        kill_fluent(folder)
        res[label] = json.loads(rj.read_text()) if rj.exists() else {'ok': False, 'error': 'no result file'}
    out = {'gpu_ok': res['gpu'].get('ok'), 'cpu_ok': res['cpu'].get('ok'),
           'gpu_error': res['gpu'].get('error'), 'cpu_error': res['cpu'].get('error')}
    if out['gpu_ok'] and out['cpu_ok']:
        import numpy as np
        qref = .5*1.225*9.12**2*2*.21*.54*.21
        g, c = np.array(res['gpu']['torque'])/qref, np.array(res['cpu']['torque'])/qref
        n = min(len(g), len(c))
        out.update(speedup=res['cpu']['s_per_step']/res['gpu']['s_per_step'],
                   gpu_s_per_step=res['gpu']['s_per_step'], cpu_s_per_step=res['cpu']['s_per_step'],
                   d_mean_cq=float(abs(g[:n].mean()-c[:n].mean())), rms_d_cq=float(np.sqrt(((g[:n]-c[:n])**2).mean())))
        out['pass'] = bool(out['speedup'] >= 2 and out['d_mean_cq'] <= .005 and out['rms_d_cq'] <= .01)
    else:
        out['pass'] = False
    (b/'result.json').write_text(json.dumps(out, indent=1)+'\n')
    log(gpu_bench=out)


REVS, SPR = 6, 180                      # amendment E: at least 6 revolutions (settle rule from rev 6) of 2-degree steps
CAP = 8                                 # amendment E: revolution cap
GPU = True                              # amendment E: design runs on the native GPU solver
VIDEO_ARGS = ('video',)                 # finalists (A16): ('video3',) = three wind views + pressure + vortex, 60 frames/rev


def complete(out):
    """A run counts only with a finished status, REVS revolutions and REVS*SPR torque samples. Returns (ok, reason)."""
    st = out/'status.json'
    if not st.exists():
        return False, 'no status.json'
    s = json.loads(st.read_text())
    revs = s.get('revs_done', 0)
    if not s.get('finished') or revs < REVS or len(s.get('cp_per_rev', [])) < revs:
        return False, f"incomplete status: finished={s.get('finished')} revs_done={revs}"
    tq = out/'torque.out'
    n = sum(1 for l in tq.read_text().splitlines() if l[:1].isdigit()) if tq.exists() else 0
    if n < revs*SPR:
        return False, f'torque samples {n} < {revs*SPR}'
    return True, 'complete'


def run(name, case, tsr):
    """Returns True only for a verified complete run."""
    R, H, chord = dims(name)
    out = D/(f'runs/{name}_tsr{tsr}_' + ('gpu' if GPU else 'd2'))
    folder = D/f'solve_{name}'
    ok, why = complete(out)
    if not ok:
        start_fluent(folder, gpu=GPU)
        log(running=f'{name} TSR {tsr}' + (' (GPU)' if GPU else ''))
        rc = py('aero.fluent3d_campaign', str(folder), str(case), str(out), str(U), str(R), str(H), str(tsr), '2', '15',
                str(CAP), 'full', *VIDEO_ARGS, logfile=Path(str(out)+'.log'))
        kill_fluent(folder)
        ok, why = complete(out)
        if rc != 0 and ok:
            why = f'complete, but driver exit code {rc}'
    st = json.loads((out/'status.json').read_text()) if (out/'status.json').exists() else {}
    log(**{f'result_{name}_{tsr}' + ('_gpu' if GPU else ''): {
        'verified_complete': ok, 'check': why, 'settled': st.get('settled'), 'cp_per_rev': st.get('cp_per_rev'),
        'cp_last3': sum(st['cp_per_rev'][-3:])/3 if len(st.get('cp_per_rev', [])) >= 3 else None,
        'ripple_dcq_per_rev': st.get('ripple_dcq_per_rev')}})
    video(out)
    if ok:
        pictures(f'{name}_{tsr}', folder, out, R, H, chord, tsr, U)
    return ok


def video(out):
    """User request: an MP4 of the saved live frames after each run (visualisation only)."""
    try:
        rc = py('aero.fluent3d_video', str(out/'frames'), str(out/'wind_movie.mp4'), '5', logfile=out/'video.log')
        log(**{f'video_{out.name}': 'ok' if (out/'wind_movie.mp4').exists() else f'failed rc={rc}'})
    except Exception as e:
        log(**{f'video_{out.name}': f'failed: {e}'})


def handover():
    """Amendment E restart: let a mesh/prepare step started by the previous queue process finish, then close its session."""
    while any(m in c for _, c in _procs('python.exe') for m in ('aero.fluent3d_mesh', 'aero.fluent3d_prepare')):
        time.sleep(30)
    for n in DESIGNS:
        for f in (D/f'mesh_{n}', D/f'solve_{n}'):
            kill_fluent(f)


def cheng_gpu():
    """Amendment E: Cheng mesh B on the GPU solver, same stopping rule, reported against the measurement."""
    out, folder = D/'runs/chengB6_tsr1.46_gpu', D/'solve_cheng_B'
    ok, why = complete(out)
    if not ok:
        start_fluent(folder, gpu=True)
        log(running='Cheng TSR 1.46 (GPU)')
        py('aero.fluent3d_campaign', str(folder), str(folder/'cheng_B6_tsr1.46.cas.h5'), str(out), '9.12', '.21', '.54',
           '1.46', '2', '15', str(CAP), 'full', 'video', logfile=Path(str(out)+'.log'))
        kill_fluent(folder)
        ok, why = complete(out)
    st = json.loads((out/'status.json').read_text()) if (out/'status.json').exists() else {}
    log(result_cheng_gpu={'verified_complete': ok, 'check': why, 'settled': st.get('settled'),
                          'cp_per_rev': st.get('cp_per_rev'), 'measured': .105})
    video(out)
    if ok:
        pictures('cheng_B6_1.46_gpu', folder, out, .21, .54, .10, 1.46, 9.12)
    return ok


def main():
    handover()
    log(stage='waiting for Cheng revolution 3')
    wait_cheng()
    pictures('cheng_B6_1.46', D/'solve_cheng_B', D/'runs/chengB6_tsr1.46_d2', .21, .54, .10, 1.46, 9.12)
    gpu_bench()
    cases = {}
    for n in DESIGNS:
        log(stage=f'meshing {n}')
        msh, size = mesh(n)
        log(**{f'mesh_used_{n}': f'{size} mm'})
        cases[n] = prepare(n, msh)
    log(stage='design runs on the GPU solver (amendment E)' if GPU else 'design runs on CPU')
    failed = [f'{n} TSR {t}' for t in TSRS for n in DESIGNS if not run(n, cases[n], t)]
    if GPU and not cheng_gpu():
        failed.append('Cheng TSR 1.46 GPU')
    log(stage='all design runs complete and verified' if not failed else f'design runs ended; NOT complete: {failed}')


if __name__ == '__main__':
    main()
