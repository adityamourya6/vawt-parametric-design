"""Bounded fixed-step continuation, retaining all-system effort and old gates."""
import csv
import json
from pathlib import Path
import numpy as np
from aero.continue_e387 import stitch
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY,restart_fields

SOURCE=Path('output/su2_linear_effort/20261115/fixed_step_cap20/cfl25')


def campaign(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    spec={'source':str(SOURCE),'checkpoint_sha256':binary_hash(SOURCE/'restart_flow.dat'),
          'source_history_sha256':binary_hash(SOURCE/'history.csv'),
          'executable_sha256':EXPECTED_BINARY,'new_updates':301,'fixed_series_offset':101,
          'original_global_offset':5105,'fixed_cfl':25.393,'linear_cap':20,'threads':1,
          'acceptance':'Unchanged aero.su2_convergence.assess plus all-system linear target observations',
          'budget':'One 301-update block; report failure rather than silently extending or relaxing gates'}
    (out/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    print('Running 301 resolved fixed-step continuation updates',flush=True)
    result=run(EXECUTABLE,SOURCE/'case.cfg',SOURCE/'ogrid_e387.su2',out/'run',
               iterations=301,threads=1,timeout_s=900,restart_source=SOURCE/'restart_flow.dat',
               iteration_offset=5105,history_fields=HISTORY)
    if result['status']!='batch_completed' or result['history_rows']!=301:
        raise RuntimeError('Continuation incomplete')
    current=read_history(out/'run/history.csv')
    joined=stitch(read_history(SOURCE/'history.csv'),current,101)
    with (out/'fixed_series_history.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(joined[0]));writer.writeheader();writer.writerows(joined)
    report={'history_screen':assess(current),
            'flow_linear_target_miss_count':sum(r['LinSolRes']>-6 for r in current),
            'transition_linear_target_miss_count':sum(r['LinSolResTrans']>-6 for r in current),
            'turbulence_linear_target_miss_count':sum(r['LinSolResTurb']>-6 for r in current),
            'maximum_flow_linear_iterations':max(r['Linear_Solver_Iterations'] for r in current),
            'source_preserved':binary_hash(SOURCE/'restart_flow.dat')==spec['checkpoint_sha256'],
            'source_preserved_history':binary_hash(SOURCE/'history.csv')==spec['source_history_sha256'],
            'fixed_series_updates':len(joined),'aerodynamic_validated':False,
            'actual_design_eligible':False,'qualified_coefficients':None}
    names,old=restart_fields(SOURCE/'restart_flow.dat')
    other,new=restart_fields(out/'run/restart_flow.dat')
    if names!=other:raise ValueError('State identities changed')
    report['state_change_relative_l2']={key:float(np.linalg.norm(new[:,i]-old[:,i]) /
                                                max(np.linalg.norm(old[:,i]),1e-30))
                                       for i,key in enumerate(names) if key in ['Density','LM_gamma','LM_Re_t']}
    (out/'assessment.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
