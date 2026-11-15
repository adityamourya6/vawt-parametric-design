"""Matched fixed-CFL pilot with adequate global linear-iteration headroom."""
import json
import re
from pathlib import Path

from aero.su2_backend import binary_hash, read_history, run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import SOURCE, EXECUTABLE, EXPECTED_BINARY


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    spec={'source_restart_sha256':binary_hash(SOURCE/'restart_flow.dat'),
          'mesh_sha256':binary_hash(SOURCE/'ogrid_e387.su2'),
          'executable_sha256':EXPECTED_BINARY,'fixed_cfl_levels':[25.393,100.0],
          'linear_iteration_cap':20,'updates_per_fork':101,'threads':1,
          'hypothesis':'Fixed pseudo-time steps can alter outer scalar residual decay; observe with flow linear target resolved',
          'scope':'Bounded numerical pilot; no physical parameter tuning or polar acceptance'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    results={}
    for label,cfl in [('cfl25',25.393),('cfl100',100.0)]:
        text=(SOURCE/'case.cfg').read_text()
        for key,value in [('CFL_ADAPT','NO'),('CFL_NUMBER',str(cfl)),
                          ('LINEAR_SOLVER_ITER','20'),('SCREEN_WRT_FREQ_INNER','10')]:
            text,n=re.subn(rf'^{key}\s*=.*$',f'{key}= {value}',text,flags=re.MULTILINE)
            if n!=1:raise ValueError(key)
        config=root/f'{label}_input.cfg';config.write_text(text)
        print(f'Running {label}, cap 20, 101 updates',flush=True)
        folder=root/label
        result=run(EXECUTABLE,config,SOURCE/'ogrid_e387.su2',folder,iterations=101,
                   threads=1,timeout_s=360,restart_source=SOURCE/'restart_flow.dat',
                   iteration_offset=5004,history_fields=HISTORY)
        if result['status']!='batch_completed' or result['history_rows']!=101:
            raise RuntimeError(f'{label} incomplete')
        rows=read_history(folder/'history.csv')
        results[label]={'final':rows[-1],
                       'max_flow_linear_iterations':max(r['Linear_Solver_Iterations'] for r in rows),
                       'flow_linear_target_miss_count':sum(r['LinSolRes']>-6 for r in rows),
                       'max_flow_linear_log_residual':max(r['LinSolRes'] for r in rows),
                       'aerodynamic_validated':False}
    if binary_hash(SOURCE/'restart_flow.dat')!=spec['source_restart_sha256']:raise ValueError('Source changed')
    report={'results':results,'source_preserved':True,'aerodynamic_validated':False}
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
