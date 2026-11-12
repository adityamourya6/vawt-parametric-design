"""Compare completed restart blocks without hiding transient or failure states."""
import json
from pathlib import Path
import re
import numpy as np
from aero.su2_backend import read_history,binary_hash
from aero.su2_convergence import assess
from aero.plot_su2_convergence import plot


def options(path):
    result={}
    for line in Path(path).read_text().splitlines():
        line=line.split('%',1)[0].strip()
        if '=' in line:
            key,value=line.split('=',1);result[key.strip()]=re.sub(r'\s+','',value)
    return result


def changed_options(previous,current):
    changed={k:{'old':previous.get(k),'new':current.get(k)} for k in previous.keys()|current.keys() if previous.get(k)!=current.get(k)}
    if set(changed)-{'RESTART_SOL','SOLUTION_FILENAME','RESTART_FILENAME','ITER'}:
        raise ValueError('Unexpected physics/numerics changes between blocks')
    if 'ITER' in changed:
        for value in changed['ITER'].values():
            if not isinstance(value,str) or not re.fullmatch(r'[1-9]\d*',value):
                raise ValueError('Iteration caps must be positive integers')
    return changed


def report(previous,current):
    previous=Path(previous);current=Path(current)
    old=read_history(previous/'history.csv');new=read_history(current/'history.csv')
    global_old=read_history(previous/'stitched_history.csv') if (previous/'stitched_history.csv').exists() else old
    offset=int(global_old[-1]['Inner_Iter'])+1
    prior=assess(old);now=assess(new)
    a=options(previous/'case.cfg');b=options(current/'case.cfg')
    changed=changed_options(a,b)
    comparison={'prior_iterations':len(global_old),'continued_iterations':len(new),
        'total_iterations':len(global_old)+len(new),'iteration_offset':offset,'changed_config_fields':changed,
        'same_mesh':binary_hash(previous/'ogrid_e387.su2')==binary_hash(current/'ogrid_e387.su2'),
        'checkpoint_input_matches_previous_output':binary_hash(previous/'restart_flow.dat')==binary_hash(current/'restart_input.dat'),
        'prior_screen':prior,'continued_screen':now,
        'restart_first_force_difference':{k:new[0][k]-old[-1][k] for k in ['CL','CD','CMz']},
        'residual_final_window_mean_change_log10':{k:float(np.mean([r[k] for r in new[-100:]])-np.mean([r[k] for r in old[-100:]])) for k in ['rms[Rho]','rms[LM_1]','rms[LM_2]']},
        'source_sha256':{name:binary_hash(name) for name in ['aero/su2_backend.py','aero/continue_e387.py','aero/su2_continuation_report.py']},
        'actual_design_eligible':False,'aerodynamic_validated':False}
    (current/'comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')
    plot(current,history_name='stitched_history.csv',output_name='stitched_convergence.png',restart_offset=offset)
    return comparison


if __name__=='__main__':
    import sys
    print(json.dumps(report(sys.argv[1],sys.argv[2]),indent=2))
