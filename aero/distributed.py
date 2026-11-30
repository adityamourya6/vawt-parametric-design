"""Multi-PC dataset generation: environment lock, cross-machine reference check, case manifest, slice runner, merge.

Workflow (one PC coordinates, every PC runs its slice):
  1. python -m aero.distributed env --label <machine-label>      writes distributed/env_<label>.json, checks the lock
  2. python -m aero.distributed refcheck --label <machine-label>  runs the reference QBlade case, compares to ours
  3. (coordinator) python -m aero.distributed manifest --n 128 --workers 3 --evaluator <id> --out distributed/manifest_<name>.json
  4. python -m aero.distributed run --manifest <file> --worker <k> --label <machine-label>
  5. (coordinator) python -m aero.distributed merge --manifest <file> --results <dir> [<dir> ...]

A machine label is a short name chosen by the user (no hostnames or personal data are recorded).
Results are accepted only from machines whose environment matches the lock and whose reference check passed.
"""
import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import qmc

from aero import optimisation as op

ROOT = Path('distributed')
LOCK = ROOT/'env_lock.json'
REFERENCE = ROOT/'reference_case.json'
PACKAGES = ('numpy', 'scipy', 'sklearn', 'matplotlib')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


# --- environment -----------------------------------------------------------------------------------------------

def environment(label):
    from aero import profile_polars as pp
    from aero import rvat_qblade as rq
    versions = {}
    for name in PACKAGES:
        try:
            versions[name] = __import__(name).__version__
        except Exception:
            versions[name] = None
    files = {}
    for key, path in (('qblade_dll', rq.QBLADE_DIR/'QBladeCE_2.0.9.7.dll'), ('xfoil_exe', pp.XFOIL)):
        files[key] = sha256(path) if Path(path).exists() else None
    try:
        commit = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(['git', 'status', '--porcelain', '--', 'aero'], capture_output=True, text=True).stdout.strip())
    except Exception:
        commit, dirty = None, None
    return {'label': label, 'python': platform.python_version(), 'os': platform.system()+' '+platform.release(),
            'packages': versions, 'files': files, 'git_commit': commit, 'aero_code_modified': dirty,
            'qblade_device': __import__('os').environ.get('QBLADE_DEVICE', '1')}


def check_environment(env, lock):
    """Mismatches against the lock: exact file hashes, Python major.minor, package major.minor."""
    problems = []
    for key, want in lock.get('files', {}).items():
        if env['files'].get(key) != want:
            problems.append(f'{key} hash differs')
    if '.'.join(env['python'].split('.')[:2]) != lock.get('python_minor'):
        problems.append(f"python {env['python']} != {lock.get('python_minor')}.x")
    for name, want in lock.get('packages_minor', {}).items():
        have = env['packages'].get(name)
        if have is None or '.'.join(str(have).split('.')[:2]) != want:
            problems.append(f'{name} {have} != {want}.x')
    if env.get('aero_code_modified'):
        problems.append('local modifications under aero/')
    return problems


def make_lock(env):
    return {'python_minor': '.'.join(env['python'].split('.')[:2]), 'files': env['files'],
            'packages_minor': {k: '.'.join(str(v).split('.')[:2]) for k, v in env['packages'].items() if v}}


# --- cross-machine reference check -----------------------------------------------------------------------------

def reference_case(folder):
    """Short fixed QBlade case (4 revolutions): unwrapped station polars, c/R 0.35, 2 blades, TSR 2.0, 6 m/s."""
    from aero import helical_qblade_v2 as h
    from aero import rvat_qblade as rq
    from aero import solidity_whatif as sw
    st, k = sw.stations('unwrapped', .35)
    rq.write_case(folder, 2.0, speed=sw.WIND, dynstall='oye', dphi_deg=5., revolutions=4, panels=20,
                  stations=st, blades=2, rho=h.RHO, nu=h.NU, radius_ref=h.R_REF*k, two_point=False)
    rq.run_case(folder)
    rows = np.genfromtxt(Path(folder)/'history.csv', delimiter=',', names=True)
    return [float(x) for x in rows['cp_qblade']]


def compare_reference(cp, ref, tol=1e-4):
    cp, ref = np.asarray(cp), np.asarray(ref)
    if cp.shape != ref.shape:
        return {'pass': False, 'reason': f'length {cp.shape} != {ref.shape}'}
    d = float(np.abs(cp-ref).max())
    last = float(abs(cp[-72:].mean()-ref[-72:].mean()))
    return {'pass': d <= tol, 'max_abs_step_diff': d, 'last_rev_mean_diff': last, 'tolerance': tol}


# --- manifest ----------------------------------------------------------------------------------------------------

def make_manifest(n, workers, evaluator_id, settings=None, seed=0, space=None, name='dataset'):
    space = space or op.Space()
    m = int(2**math.ceil(math.log2(max(n, 2))))
    U = qmc.Sobol(space.dim, scramble=True, seed=seed).random(m)[:n]
    designs = []
    for i, u in enumerate(U):
        params = space.decode(u)
        spec = {'params': params, 'evaluator': evaluator_id, 'settings': settings or {}}
        did = 'd'+digest(params)[:12]
        designs.append({'id': did, 'index': i, 'worker': i % workers, 'u': [float(x) for x in u], 'params': params,
                        'input_hash': digest(spec)})
    ids = [d['id'] for d in designs]
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate design ids')
    return {'name': name, 'schema': 1, 'evaluator': evaluator_id, 'settings': settings or {}, 'seed': seed,
            'workers': workers, 'bounds_file': str(op.BOUNDS_FILE), 'designs': designs}


# --- slice runner -------------------------------------------------------------------------------------------------

def _screen(geometry, params):
    from aero import screen_evaluator
    return screen_evaluator.evaluate(geometry, params)


# 'qblade-screen-v2' is an UNVALIDATED screen (plans/SCREEN_AND_CONFIRM.md, amendment A2: TSR 1.0-1.5, power + ripple):
# it ranks designs; Fluent confirms finalists. v1 (TSR to 1.75, no ripple) is retired and not mixed with v2.
def _screen_v3(geometry, params):
    from aero import screen_evaluator
    return screen_evaluator.evaluate_v3(geometry, params)


EVALUATORS = {'standin': op.standin_evaluator, 'qblade-screen-v2': _screen, 'qblade-screen-v3': _screen_v3}


def run_slice(manifest, worker, out_dir, env, evaluator=None, gate=op.geometry_gate, space=None):
    space = space or op.Space()
    evaluator = evaluator or EVALUATORS[manifest['evaluator']]
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    done = 0
    for d in manifest['designs']:
        if d['worker'] != worker:
            continue
        f = out/f"{d['id']}.json"
        if f.exists() and json.loads(f.read_text()).get('input_hash') == d['input_hash']:
            continue
        started = time.time()
        geometry, reason = gate(space, d['params'], d['id'])
        row = {'id': d['id'], 'input_hash': d['input_hash'], 'evaluator': manifest['evaluator'],
               'feasible': geometry is not None, 'gate_reason': reason, 'valid': False, 'objective': None,
               'details': None, 'env_label': env['label'], 'env_digest': digest(env), 'git_commit': env.get('git_commit')}
        if geometry is not None:
            try:
                res = evaluator(geometry, d['params'])
                row.update(valid=bool(res['valid']) and math.isfinite(res['objective']), objective=float(res['objective']),
                           details=res.get('details'), ripple_dcq=res.get('ripple_dcq'), ripple_valid=res.get('ripple_valid'),
                           power_w_mean=res.get('power_w_mean'), power_w_best=res.get('power_w_best'))
            except Exception as error:
                row['details'] = {'evaluator_error': f'{type(error).__name__}: {str(error)[:200]}'}
        row['wall_s'] = time.time()-started
        f.write_text(json.dumps(row, indent=1, default=str)+'\n')
        done += 1
    return done


# --- merge --------------------------------------------------------------------------------------------------------

def merge(manifest, result_dirs, accepted_env_digests=None, tol=1e-9):
    """Validate every result against the manifest; report missing, rejected and conflicting results."""
    by_id = {d['id']: d for d in manifest['designs']}
    seen, rejected, conflicts = {}, [], []
    for rd in result_dirs:
        for f in sorted(Path(rd).glob('d*.json')):
            r = json.loads(f.read_text())
            why = None
            if r.get('id') not in by_id:
                why = 'unknown id'
            elif r.get('input_hash') != by_id[r['id']]['input_hash']:
                why = 'input hash mismatch'
            elif r.get('evaluator') != manifest['evaluator']:
                why = 'evaluator mismatch'
            elif accepted_env_digests is not None and r.get('env_digest') not in accepted_env_digests:
                why = 'environment not accepted'
            if why:
                rejected.append({'file': str(f), 'reason': why}); continue
            if r['id'] in seen:
                a, b = seen[r['id']]['objective'], r['objective']
                same = (a is None and b is None) or (a is not None and b is not None and abs(a-b) <= tol)
                if not same:
                    conflicts.append({'id': r['id'], 'values': [a, b]})
                continue
            seen[r['id']] = r
    missing = [i for i in by_id if i not in seen]
    rows = [{**by_id[i], **{k: seen[i][k] for k in ('feasible', 'valid', 'objective', 'details', 'env_label', 'gate_reason')}, 'ripple_dcq': seen[i].get('ripple_dcq'), 'ripple_valid': seen[i].get('ripple_valid'), 'power_w_mean': seen[i].get('power_w_mean'), 'power_w_best': seen[i].get('power_w_best')}
            for i in by_id if i in seen]
    return {'rows': rows, 'missing': missing, 'rejected': rejected, 'conflicts': conflicts,
            'complete': not missing and not conflicts}


# --- CLI -----------------------------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('env', 'lock', 'refcheck', 'makeref', 'manifest', 'run', 'merge'))
    ap.add_argument('--label'); ap.add_argument('--manifest'); ap.add_argument('--worker', type=int)
    ap.add_argument('--n', type=int); ap.add_argument('--workers', type=int); ap.add_argument('--evaluator')
    ap.add_argument('--out'); ap.add_argument('--results', nargs='*'); ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args(argv)
    ROOT.mkdir(exist_ok=True)
    if a.cmd in ('env', 'lock'):
        env = environment(a.label)
        (ROOT/f'env_{a.label}.json').write_text(json.dumps(env, indent=1)+'\n')
        if a.cmd == 'lock':
            LOCK.write_text(json.dumps(make_lock(env), indent=1)+'\n')
        problems = check_environment(env, json.loads(LOCK.read_text())) if LOCK.exists() else ['no lock file']
        print(json.dumps({'label': a.label, 'problems': problems, 'pass': not problems}, indent=1))
    elif a.cmd in ('refcheck', 'makeref'):
        cp = reference_case(ROOT/f'refcase_{a.label}')
        if a.cmd == 'makeref':
            REFERENCE.write_text(json.dumps({'cp_qblade': cp, 'made_by': a.label}, indent=1)+'\n')
        res = compare_reference(cp, json.loads(REFERENCE.read_text())['cp_qblade'])
        (ROOT/f'refcheck_{a.label}.json').write_text(json.dumps(res, indent=1)+'\n')
        print(json.dumps(res, indent=1))
    elif a.cmd == 'manifest':
        m = make_manifest(a.n, a.workers, a.evaluator, seed=a.seed, name=Path(a.out).stem)
        Path(a.out).write_text(json.dumps(m, indent=1)+'\n')
        print(f"{len(m['designs'])} designs over {a.workers} workers -> {a.out}")
    elif a.cmd == 'run':
        m = json.loads(Path(a.manifest).read_text())
        env = environment(a.label)
        print(run_slice(m, a.worker, ROOT/'results'/m['name']/a.label, env), 'designs evaluated')
    elif a.cmd == 'merge':
        m = json.loads(Path(a.manifest).read_text())
        res = merge(m, a.results)
        Path(a.manifest).with_name(m['name']+'_merged.json').write_text(json.dumps(res, indent=1, default=str)+'\n')
        print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in res.items()}, indent=1))


if __name__ == '__main__':
    main()
