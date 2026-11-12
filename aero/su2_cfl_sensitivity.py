"""Paired steady numerical diagnostic; never merge forks into the main history."""
import json
from pathlib import Path
import re
import numpy as np
from aero.su2_backend import run,read_history,binary_hash
from aero.su2_convergence import assess
from aero.su2_continuation_report import options


def validate_pair(adaptive,fixed):
    changed={k for k in adaptive.keys()|fixed.keys() if adaptive.get(k)!=fixed.get(k)}
    if changed!={'CFL_ADAPT'} or (adaptive.get('CFL_ADAPT'),fixed.get('CFL_ADAPT'))!=('YES','NO'):
        raise ValueError('Pair differs in more than the declared control')


def prepare(source_folder,destination):
    source=Path(source_folder);root=Path(destination)
    if json.loads((source/'run.json').read_text())['status']!='batch_completed':raise ValueError('Completed source run required')
    root.mkdir(parents=True,exist_ok=False)
    text=(source/'case.cfg').read_text()
    if options(source/'case.cfg').get('CFL_ADAPT')!='YES':raise ValueError('Expected adaptive source case')
    history=read_history(source/'stitched_history.csv')
    for label,value in [('adaptive','YES'),('fixed','NO')]:
        (root/f'{label}_input.cfg').write_text(re.sub(r'^CFL_ADAPT\s*=.*$',f'CFL_ADAPT= {value}',text,flags=re.MULTILINE))
    spec={'source_folder':str(source),'checkpoint_sha256':binary_hash(source/'restart_flow.dat'),
        'source_global_updates':int(history[-1]['Inner_Iter'])+1,'iterations_per_fork':301,'threads_per_fork':1,
        'changed_control':'CFL_ADAPT only; fixed trial retains CFL_NUMBER=1',
        'scope':'Short numerical sensitivity, not equal pseudo-time advance or a convergence repair',
        'actual_design_eligible':False}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    return spec


def trial(executable,root,label):
    root=Path(root)
    if label not in ['adaptive','fixed']:raise ValueError('Unknown sensitivity fork')
    spec=json.loads((root/'experiment.json').read_text());source=Path(spec['source_folder'])
    if binary_hash(source/'restart_flow.dat')!=spec['checkpoint_sha256']:raise ValueError('Source checkpoint changed')
    return run(executable,root/f'{label}_input.cfg',source/'ogrid_e387.su2',root/label,
        iterations=spec['iterations_per_fork'],threads=1,timeout_s=900,
        restart_source=source/'restart_flow.dat',iteration_offset=spec['source_global_updates'])


def analyze(root):
    root=Path(root);spec=json.loads((root/'experiment.json').read_text());rows=[]
    a=options(root/'adaptive/case.cfg');b=options(root/'fixed/case.cfg')
    validate_pair(a,b)
    for label in ['adaptive','fixed']:
        folder=root/label;run_data=json.loads((folder/'run.json').read_text())
        if run_data['input_sha256']['restart_input.dat']!=spec['checkpoint_sha256']:raise ValueError('Mismatched fork input')
        history=read_history(folder/'history.csv')
        rows.append({'fork':label,'batch_status':run_data['status'],'history_rows':len(history),
            'screen':assess(history),'first_forces':{k:history[0][k] for k in ['CL','CD','CMz']},
            'final_forces':{k:history[-1][k] for k in ['CL','CD','CMz']},
            'final_window_mean_log10_rms':{k:float(np.mean([r[k] for r in history[-100:]])) for k in ['rms[Rho]','rms[LM_1]','rms[LM_2]']},
            'executable_sha256':run_data['executable_sha256'],
            'mesh_sha256':run_data['input_sha256']['ogrid_e387.su2']})
    if rows[0]['executable_sha256']!=rows[1]['executable_sha256']:raise ValueError('Mismatched solver binaries')
    if rows[0]['mesh_sha256']!=rows[1]['mesh_sha256']:raise ValueError('Mismatched fork meshes')
    report={'experiment':spec,'results':rows,'main_history_modified':False,
        'scope':'Lower fixed CFL can flatten forces by slowing iteration; residual and physical gates remain separate',
        'accepted_repair':False,'aerodynamic_validated':False,'actual_design_eligible':False,
        'source_sha256':binary_hash('aero/su2_cfl_sensitivity.py')}
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    import sys
    if sys.argv[1]=='prepare':result=prepare(sys.argv[2],sys.argv[3])
    elif sys.argv[1]=='run':result=trial(sys.argv[2],sys.argv[3],sys.argv[4])
    elif sys.argv[1]=='analyze':result=analyze(sys.argv[2])
    else:raise ValueError('Expected prepare/run/analyze')
    print(json.dumps(result,indent=2))
