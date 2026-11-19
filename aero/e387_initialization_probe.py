"""Registered three-update cold/warm feasibility check; no convergence claim."""
import gzip
import json
from pathlib import Path
import re
import shutil
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY

SOURCE = Path('output/e387_acoustic_cfl_long/20261118/matched301/cfl20')
AUDIT = Path('output/e387_initialization_audit/20261118/reference_route/audit.json')


def configuration(text, warm):
    for key, value in [('ITER','3'), ('OUTPUT_WRT_FREQ','1'), ('RESTART_SOL','YES' if warm else 'NO')]:
        text, n = re.subn(r'^'+key+r'\s*=.*$', key+'= '+value, text, flags=re.M)
        if n != 1: raise ValueError('Missing/duplicate option: '+key)
    return text


def prepare(destination):
    audit = json.loads(AUDIT.read_text())
    if audit['lineages']['cfl20']['completed_lineage_updates'] != 2034:
        raise ValueError('Unexpected audited source')
    source_state = audit['lineages']['cfl20']['chain'][-1]
    if binary_hash(SOURCE/'restart_flow.dat') != source_state['sha256']:
        raise ValueError('Audited native changed')
    if binary_hash(SOURCE/'case.cfg') != source_state['case_sha256'] or binary_hash(SOURCE/'run.json') != source_state['run_metadata_sha256']:
        raise ValueError('Audited source settings/metadata changed')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY: raise ValueError('Executable changed')
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n')
    names = ['case.cfg','restart_flow.dat','history.csv','run.json','mesh.su2.gz']
    spec = {'source':str(SOURCE), 'source_completed_updates':2034,
            'source_sha256':{n:binary_hash(SOURCE/n) for n in names},
            'audit_sha256':binary_hash(AUDIT), 'executable_sha256':EXPECTED_BINARY,
            'updates_each':3, 'threads':1, 'timeout_s_each':300,
            'cases':{'fresh':{'restart':False,'offset':0}, 'warm':{'restart':True,'offset':2034}},
            'hypothesis':'Determine whether current CFL20/cap80 settings support finite zero-inner-miss startup from freestream as well as the protected warm state before considering a longer fresh-start experiment.',
            'acceptance':'Three consecutive finite records, zero flow/SST/LM target misses, finite/sign native/wall endpoint, exact final base/numbered identity, preserved inputs. Any miss fails feasibility; three records cannot trigger the existing five-miss guard.',
            'stop_rule':'Existing history guard, solver failure,3 updates or300 seconds per case. Preserve failures; no automatic extension.',
            'limits':'Only initialization varied between cases. Different initial states preclude common-state speedup inference. Feasibility is not convergence, proof of a cause, physical validation or permission to release polars.'}
    (root/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    mesh = root/'mesh.su2'; mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    prior = json.loads((SOURCE/'run.json').read_text())
    if binary_hash(mesh) != prior['input_sha256']['mesh.su2']: raise ValueError('Mesh changed')
    for label, case in spec['cases'].items():
        (root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(), case['restart']))


def run_cases(destination):
    root = Path(destination); spec = json.loads((root/'experiment.json').read_text())
    if binary_hash(EXECUTABLE) != spec['executable_sha256'] or binary_hash(AUDIT) != spec['audit_sha256']:
        raise ValueError('Audited inputs changed')
    for label, case in spec['cases'].items():
        if any(binary_hash(SOURCE/n) != sha for n,sha in spec['source_sha256'].items()): raise ValueError('Source changed')
        if binary_hash(root/'mesh.su2') != json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2']:
            raise ValueError('Prepared mesh changed')
        if (root/(label+'_input.cfg')).read_text() != configuration((SOURCE/'case.cfg').read_text(),case['restart']):
            raise ValueError('Prepared configuration changed')
        result = run(EXECUTABLE, root/(label+'_input.cfg'), root/'mesh.su2', root/label,
                     iterations=3, timeout_s=300, threads=1,
                     restart_source=SOURCE/'restart_flow.dat' if case['restart'] else None,
                     iteration_offset=case['offset'], history_fields=HISTORY, stop_condition=history_guard)
        shutil.copyfile(SOURCE/'mesh.su2.gz', root/label/'mesh.su2.gz')
        print(label+': '+result['status'], flush=True)


def analyze(destination):
    root = Path(destination); spec = json.loads((root/'experiment.json').read_text()); cases = {}
    for label, case in spec['cases'].items():
        folder = root/label; batch = json.loads((folder/'run.json').read_text())
        states = None; error = None; same = None
        try: rows = read_history(folder/'history.csv')
        except (ValueError, FileNotFoundError, TypeError, AttributeError) as exc:
            rows = []; error = str(exc)
        if batch['status'] == 'batch_completed' and len(rows) == 3:
            try:
                states = snapshot(folder, 2, case['offset'])
                same = {'restart':binary_hash(folder/'restart_flow.dat') == states['restart']['sha256'],
                        'wall':binary_hash(folder/'surface_flow.vtk') == states['wall_sha256']}
            except (ValueError, FileNotFoundError) as exc: error = str(exc)
        misses = {k:sum(v[k] > -6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
        consecutive = [v['Inner_Iter'] for v in rows] == [0,1,2]
        fixed_cfl = bool(rows) and all(v['Min CFL']==20 and v['Max CFL']==20 for v in rows)
        source_cfg, actual_cfg = options(SOURCE/'case.cfg'), options(folder/'case.cfg')
        expected = {'ITER','OUTPUT_WRT_FREQ'} | (set() if case['restart'] else {'RESTART_SOL'})
        if {k for k in source_cfg.keys()|actual_cfg.keys() if source_cfg.get(k)!=actual_cfg.get(k)} != expected:
            raise ValueError('Unexpected source-to-probe setting changes')
        feasible = bool(consecutive and batch['status']=='batch_completed' and states and not error
                        and fixed_cfl and all(states['state_sign_checks'].values()) and all(same.values()) and not any(misses.values()))
        cases[label] = {'status':batch['status'], 'completed_updates':len(rows), 'consecutive':consecutive,
                        'fixed_cfl_verified':fixed_cfl,
                        'linear_target_misses':misses, 'state':states, 'state_error':error,
                        'base_equals_final_numbered':same, 'numerically_feasible':feasible,
                        'history_screen':assess(rows), 'qualified_coefficients':None}
    a,b = options(root/'fresh/case.cfg'), options(root/'warm/case.cfg')
    if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)} != {'RESTART_SOL'}:
        raise ValueError('Unexpected paired configuration differences')
    if (root/'fresh/restart_input.dat').exists(): raise ValueError('Fresh case unexpectedly has restart input')
    if binary_hash(root/'warm/restart_input.dat') != spec['source_sha256']['restart_flow.dat']:
        raise ValueError('Warm source changed')
    preserved = {n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    if not all(preserved.values()): raise ValueError('Source changed')
    r = {'cases':cases, 'source_preserved':preserved, 'aerodynamic_validated':False,
         'actual_design_eligible':False, 'qualified_coefficients':None, 'candidate_promoted':False,
         'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:{n:c[n] for n in ['status','completed_updates','linear_target_misses','numerically_feasible']} for k,c in cases.items()},indent=2))
    return r


if __name__ == '__main__':
    import sys
    {'prepare':prepare,'run':run_cases,'analyze':analyze}[sys.argv[1]](sys.argv[2])
