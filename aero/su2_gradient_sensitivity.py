"""Matched E387 gradient-operator experiment with unchanged physical inputs."""
import json
import re
import time
from pathlib import Path

from aero.su2_backend import binary_hash, read_history, run
from aero.su2_convergence import assess
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY

SOURCE=Path('output/su2_linear_effort/20261115/fixed_step_cap20/cfl25')
CONTROL=Path('output/su2_linear_effort/20261115/resolved_continuation/run')


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable identity differs')
    checkpoint=SOURCE/'restart_flow.dat'
    control=json.loads((CONTROL/'run.json').read_text())
    if control['input_sha256']['restart_input.dat']!=binary_hash(checkpoint):
        raise ValueError('Control did not use the intended identical checkpoint')
    spec={'checkpoint_sha256':binary_hash(checkpoint),
          'mesh_sha256':binary_hash(SOURCE/'ogrid_e387.su2'),
          'executable_sha256':EXPECTED_BINARY,'control':str(CONTROL),
          'changed_control':'NUM_METHOD_GRAD: GREEN_GAUSS -> WEIGHTED_LEAST_SQUARES',
          'new_updates':301,'threads':1,'fixed_cfl':25.393,'linear_cap':20,
          'hypothesis':'Spatial-gradient reconstruction may affect transition transport and nonlinear residual behavior',
          'rationale_url':'https://su2code.github.io/vandv/LM_transition/',
          'rationale_scope':'Published SU2 E387 V&V uses weighted least squares; other validation settings differ',
          'acceptance':'Unchanged three-window history screen; physical accuracy still requires separate validation',
          'interpretation':'A changed discrete operator can cause an initial adjustment. An unconverged endpoint is not an accuracy comparison.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    text,n=re.subn(r'^NUM_METHOD_GRAD\s*=.*$','NUM_METHOD_GRAD= WEIGHTED_LEAST_SQUARES',
                   (CONTROL/'case.cfg').read_text(),flags=re.MULTILINE)
    if n!=1:raise ValueError('Expected one gradient definition')
    config=root/'input.cfg';config.write_text(text)
    print('Running 301 matched weighted-least-squares updates',flush=True)
    start=time.perf_counter()
    result=run(EXECUTABLE,config,SOURCE/'ogrid_e387.su2',root/'wls',iterations=301,
               threads=1,timeout_s=900,restart_source=checkpoint,iteration_offset=5105,
               history_fields=HISTORY)
    elapsed=time.perf_counter()-start
    if result['status']!='batch_completed' or result['history_rows']!=301:
        raise RuntimeError('Gradient experiment did not complete')
    a,b=options(CONTROL/'case.cfg'),options(root/'wls/case.cfg')
    changed={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    if changed!={'NUM_METHOD_GRAD'}:raise ValueError(f'Unexpected changes {changed}')
    rows=read_history(root/'wls/history.csv');prior=read_history(CONTROL/'history.csv')
    if len(prior)!=len(rows):raise ValueError('Control history length differs')
    report={'changed_options':sorted(changed),'wall_seconds':elapsed,
            'control_screen':assess(prior),'wls_screen':assess(rows),
            'linear_target_misses':{key:sum(r[key]>-6 for r in rows)
                                    for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
            'max_flow_linear_iterations':max(r['Linear_Solver_Iterations'] for r in rows),
            'source_preserved':binary_hash(checkpoint)==spec['checkpoint_sha256'],
            'aerodynamic_validated':False,'actual_design_eligible':False,
            'qualified_coefficients':None}
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
