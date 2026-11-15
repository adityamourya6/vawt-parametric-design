"""Short high-CFL prefix comparison with additional flow linear headroom."""
import json
import re
from pathlib import Path
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_reproducibility import SOURCE, EXECUTABLE, EXPECTED_BINARY
from aero.su2_linear_effort import HISTORY

BASE=Path('output/su2_linear_effort/20261115/fixed_step_cap20/cfl100')


def campaign(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    spec={'baseline':str(BASE),'source_restart_sha256':binary_hash(SOURCE/'restart_flow.dat'),
          'updates':21,'fixed_cfl':100,'changed_control':'LINEAR_SOLVER_ITER 20 -> 40',
          'alignment':'local history rows 0..20 compared with original 101-update fork prefix',
          'scope':'Headroom check only; insufficient for a steady convergence verdict'}
    (out/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    text,n=re.subn(r'^LINEAR_SOLVER_ITER\s*=.*$','LINEAR_SOLVER_ITER= 40',
                   (BASE/'case.cfg').read_text(),flags=re.MULTILINE)
    if n!=1:raise ValueError('Unexpected cap definition')
    config=out/'input.cfg';config.write_text(text)
    result=run(EXECUTABLE,config,SOURCE/'ogrid_e387.su2',out/'cap40',iterations=21,
               threads=1,timeout_s=180,restart_source=SOURCE/'restart_flow.dat',
               iteration_offset=5004,history_fields=HISTORY)
    if result['status']!='batch_completed' or result['history_rows']!=21:
        raise RuntimeError('Follow-up incomplete')
    rows=read_history(out/'cap40/history.csv');old=read_history(BASE/'history.csv')[:21]
    report={'max_flow_linear_iterations':max(r['Linear_Solver_Iterations'] for r in rows),
            'flow_linear_target_miss_count':sum(r['LinSolRes']>-6 for r in rows),
            'final':rows[-1],
            'prefix_max_force_abs_difference':{k:max(abs(a[k]-b[k]) for a,b in zip(rows,old))
                                               for k in ['CL','CD','CMz']},
            'prefix_max_transition_log_residual_abs_difference':max(abs(a['rms[LM_2]']-b['rms[LM_2]'])
                                                                   for a,b in zip(rows,old)),
            'source_preserved':binary_hash(SOURCE/'restart_flow.dat')==spec['source_restart_sha256'],
            'aerodynamic_validated':False}
    (out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
