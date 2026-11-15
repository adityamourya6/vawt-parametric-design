"""Isolate global linear iteration cap at fixed CFL and capture all systems."""
import json
import re
from pathlib import Path
import numpy as np
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_reproducibility import SOURCE, EXECUTABLE, EXPECTED_BINARY

HISTORY = ('ITER','RMS_RES','AERO_COEFF','LINSOL','CFL_NUMBER')


def campaign(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    spec={'source_restart_sha256':binary_hash(SOURCE/'restart_flow.dat'),
          'mesh_sha256':binary_hash(SOURCE/'ogrid_e387.su2'),
          'executable_sha256':EXPECTED_BINARY,'iterations_per_fork':101,
          'fixed_cfl':25.393,'threads':1,'caps':[5,10],
          'hypothesis':'Global iteration cap may bind flow or turbulence even when transition uses two iterations',
          'interpretation':'Short numerical diagnosis only; cannot establish steady convergence or physical validity'}
    (out/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    results={}
    for cap in spec['caps']:
        text=(SOURCE/'case.cfg').read_text()
        for key,value in [('CFL_ADAPT','NO'),('CFL_NUMBER','25.393'),
                          ('LINEAR_SOLVER_ITER',str(cap)),('SCREEN_WRT_FREQ_INNER','10')]:
            text,n=re.subn(rf'^{key}\s*=.*$',f'{key}= {value}',text,flags=re.MULTILINE)
            if n!=1:raise ValueError(f'Expected one {key}')
        config=out/f'cap{cap}_input.cfg';config.write_text(text)
        print(f'Running cap {cap}, fixed CFL 25.393, 101 updates',flush=True)
        folder=out/f'cap{cap}'
        result=run(EXECUTABLE,config,SOURCE/'ogrid_e387.su2',folder,
                   iterations=101,threads=1,timeout_s=240,
                   restart_source=SOURCE/'restart_flow.dat',iteration_offset=5004,
                   history_fields=HISTORY)
        if result['status']!='batch_completed' or result['history_rows']!=101:
            raise RuntimeError('Incomplete diagnostic')
        rows=read_history(folder/'history.csv')
        effort={}
        for key in ['Linear_Solver_Iterations','LinSolIterTurb','LinSolIterTrans']:
            values=[r[key] for r in rows]
            effort[key]={'min':min(values),'max':max(values),
                         'mean':float(np.mean(values)), 'at_cap_count':sum(v==cap for v in values)}
        results[str(cap)]={'linear_effort':effort,'final':rows[-1],
                          'run_status':result['status'],'aerodynamic_validated':False}
    if binary_hash(SOURCE/'restart_flow.dat')!=spec['source_restart_sha256']:
        raise RuntimeError('Source changed')
    report={'results':results,'aerodynamic_validated':False,'source_preserved':True}
    (out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)
    return report


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
