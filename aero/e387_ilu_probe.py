"""Matched-state preconditioner efficiency test, not an outer convergence cure."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import time
import urllib.request
import numpy as np
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

SOURCE = Path('output/e387_fresh_convergence/20261118/continuous301/run')
CACHE = Path.home()/'AppData/Local/Temp/vawt_su2_860_audit'
FILES = {
 'Common/src/linear_algebra/CSysSolve.cpp':('c99cd7f7a37fa0fd9ab1784b36ce0a9de0cdd6e9c663e863cace78bf670df707',[(1455,1465),(1496,1508),(1525,1541)]),
 'Common/src/CConfig.cpp':('17cbab1350fe9d5f24cb61e8084d9a21fd7f749b5c1cc6776f148a17bf4ad1bf',[(2003,2006),(2019,2022)]),
 'config_template.cfg':('2c9b545c644bf59b7045869086ce3011d4a606081d1bd1da50ade3bc936321d2',[(1743,1756)]),
}


def configuration(text, preconditioner):
    if preconditioner not in ['LU_SGS','ILU']: raise ValueError('Unregistered preconditioner')
    for key,value in [('RESTART_SOL','YES'),('ITER','10'),('OUTPUT_WRT_FREQ','10'),('LINEAR_SOLVER_PREC',preconditioner)]:
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    if re.search(r'^LINEAR_SOLVER_ILU_FILL_IN\s*=',text,re.M):raise ValueError('Unexpected explicit source ILU fill')
    return text+'\nLINEAR_SOLVER_ILU_FILL_IN= 0\n'


def assess_candidate(control, candidate, force_max_abs, state_max_rel, wall_max_rel):
    # Deliberately operational, preregistered short-trajectory screens. These
    # are not physical error bounds derived from the inner residual tolerance.
    consistency=force_max_abs<=1e-5 and state_max_rel<=1e-4 and wall_max_rel<=1e-3
    lower_work=candidate['flow_linear_total']<=.8*control['flow_linear_total']
    lower_time=candidate['seconds']<=.8*control['seconds']
    return {'short_trajectory_consistency':bool(consistency), 'flow_work_reduced_at_least20percent':bool(lower_work),
            'single_pass_time_reduced_at_least20percent':bool(lower_time),
            'promising_efficiency_candidate':bool(control['feasible'] and candidate['feasible'] and consistency and lower_work and lower_time),
            'scope':'One serial pair, not a repeated timing benchmark or outer-convergence speedup; no production promotion.'}


def prepare(destination):
    accepted=json.loads((SOURCE.parent/'analysis.json').read_text())
    if not accepted['limited_numerical_checks_passed']:raise ValueError('Source integrity/inner checks failed')
    if binary_hash(SOURCE/'restart_flow.dat')!=accepted['snapshots'][-1]['restart']['sha256']:raise ValueError('Source native changed')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n')
    sources=[]
    for relative,(sha,ranges) in FILES.items():
        url='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+relative
        raw=urllib.request.urlopen(url,timeout=30).read()
        if raw!=(CACHE/Path(relative).name).read_bytes() or hashlib.sha256(raw).hexdigest()!=sha:
            raise ValueError('Tagged source changed')
        lines=raw.decode().splitlines()
        sources.append({'url':url,'sha256':sha,'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    (root/'tagged_sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    names=['case.cfg','history.csv','restart_flow.dat','surface_flow.vtk','run.json','mesh.su2.gz']
    spec={'source':str(SOURCE),'source_completed_updates':301,'source_sha256':{n:binary_hash(SOURCE/n) for n in names},
          'source_analysis_sha256':binary_hash(SOURCE.parent/'analysis.json'),'executable_sha256':EXPECTED_BINARY,
          'mesh_sha256':json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2'],
          'cases':{'lu_sgs':'LU_SGS','ilu0':'ILU'},'updates_each':10,'timeout_s_each':300,'threads':1,
          'hypothesis':'Zero-fill ILU may lower the cost of meeting the same implicit-system tolerance at fixed CFL20, enabling affordable later convergence tests. It is not hypothesized to change the intended nonlinear residual or establish an outer-convergence cure.',
          'numerical_feasibility':'Ten consecutive finite records, zero flow/SST/LM target misses, fixed CFL20, finite/sign endpoint, matching base/numbered files and protected source identities.',
          'operational_candidate_screen':{'force_max_absolute_difference':1e-5,'maximum_noncoordinate_native_field_relative_l2':1e-4,'maximum_paired_wall_Cp_Cf_relative_l2':1e-3,'minimum_flow_linear_work_reduction_fraction':.2,'minimum_single_pass_wall_time_reduction_fraction':.2},
          'screen_limits':'Preregistered short numerical-consistency/material-benefit screens, not error bounds derived from1e-6 tolerance or physical accuracy requirements. Report failures without fitting thresholds afterward.',
          'execution':'Serial LU_SGS then ILU, one thread, no overlapping study worker. Wall time includes import/output; one order is not a repeated timing benchmark.',
          'stop_rule':'Existing five-consecutive-inner-miss/nonfinite/malformed guard, solver failure,10 updates or300 seconds per case. No automatic extension.',
          'decision':'Any missed target or failed consistency screen blocks candidate status. Even success permits only further bounded verification, not production defaults, outer convergence or aerodynamic labels.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh differs')
    for label,prec in spec['cases'].items():(root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),prec))


def protected(root):
    spec=json.loads((Path(root)/'experiment.json').read_text())
    checks={n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    checks['source_analysis']=binary_hash(SOURCE.parent/'analysis.json')==spec['source_analysis_sha256']
    if not all(checks.values()):raise ValueError('Protected source changed')
    return checks


def run_cases(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    for label,prec in spec['cases'].items():
        protected(root)
        if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh differs')
        if (root/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),prec):raise ValueError('Prepared settings differ')
        start=time.perf_counter()
        r=run(EXECUTABLE,root/(label+'_input.cfg'),root/'mesh.su2',root/label,iterations=10,threads=1,timeout_s=300,
              restart_source=SOURCE/'restart_flow.dat',iteration_offset=301,history_fields=HISTORY,stop_condition=history_guard)
        (root/label/'timing.json').write_text(json.dumps({'seconds':time.perf_counter()-start},indent=2)+'\n')
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz')
        print(label+': '+r['status'],flush=True)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={};histories={}
    for label,prec in spec['cases'].items():
        folder=root/label;batch=json.loads((folder/'run.json').read_text());error=None;state=None;same=None
        try:rows=read_history(folder/'history.csv')
        except (ValueError,FileNotFoundError,TypeError,AttributeError) as exc:rows=[];error=str(exc)
        a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
        expected={'ITER','RESTART_SOL','OUTPUT_WRT_FREQ','LINEAR_SOLVER_ILU_FILL_IN'}|({'LINEAR_SOLVER_PREC'} if prec=='ILU' else set())
        if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!=expected:raise ValueError('Unexpected source setting changes')
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Common start differs')
        complete=batch['status']=='batch_completed' and len(rows)==10
        if complete:
            try:
                state=snapshot(folder,9,301)
                same={'restart':binary_hash(folder/'restart_flow.dat')==state['restart']['sha256'],
                      'wall':binary_hash(folder/'surface_flow.vtk')==state['wall_sha256']}
            except (ValueError,FileNotFoundError) as exc:error=str(exc)
        misses={k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
        consecutive=[v['Inner_Iter'] for v in rows]==list(range(10))
        fixed=bool(rows) and all(v['Min CFL']==20 and v['Max CFL']==20 for v in rows)
        feasible=bool(complete and consecutive and fixed and state and all(state['state_sign_checks'].values()) and same and all(same.values()) and not any(misses.values()))
        cases[label]={'batch_status':batch['status'],'completed_updates':len(rows),'parse_or_state_error':error,
                      'linear_target_misses':misses,'fixed_cfl_verified':fixed,'state':state,'base_equals_numbered':same,
                      'feasible':feasible,'flow_linear_total':sum(v['Linear_Solver_Iterations'] for v in rows),
                      'flow_linear_range':[min(v['Linear_Solver_Iterations'] for v in rows),max(v['Linear_Solver_Iterations'] for v in rows)] if rows else None,
                      'seconds':json.loads((folder/'timing.json').read_text())['seconds'],'history_screen':assess(rows)}
        histories[label]=rows
    a,b=options(root/'lu_sgs/case.cfg'),options(root/'ilu0/case.cfg')
    if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!={'LINEAR_SOLVER_PREC'}:raise ValueError('Unexpected paired setting differences')
    comparison=None;decision={'promising_efficiency_candidate':False,'reason':'Incomplete/invalid comparison'}
    if all(c['state'] for c in cases.values()) and all(len(v)==10 for v in histories.values()):
        force={k:max(abs(a[k]-b[k]) for a,b in zip(histories['lu_sgs'],histories['ilu0'])) for k in ['CL','CD','CMz']}
        fields={}
        x,y=[np.frombuffer((root/label/'restart_flow.dat').read_bytes(),dtype='<f8',offset=350,count=1757750).reshape(175775,10) for label in ['lu_sgs','ilu0']]
        for j,key in enumerate(cases['lu_sgs']['state']['restart']['field_names']):
            if j>=2:fields[key]=float(np.linalg.norm(y[:,j]-x[:,j])/max(np.linalg.norm(x[:,j]),1e-30))
        wall=wall_comparison(root/'lu_sgs/surface_flow.vtk',root/'ilu0/surface_flow.vtk')
        wall_max=max(wall['fields'][k]['relative_l2_change'] for k in ['Pressure_Coefficient','Skin_Friction_Coefficient'])
        comparison={'history_force_max_absolute_differences':force,'native_field_relative_l2_differences':fields,'paired_wall':wall}
        decision=assess_candidate(cases['lu_sgs'],cases['ilu0'],max(force.values()),max(fields.values()),wall_max)
    result={'cases':cases,'comparison':comparison,'decision':decision,'protected':protected(root),
            'aerodynamic_validated':False,'actual_design_eligible':False,'qualified_coefficients':None,'production_setting_promoted':False}
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'cases':{k:{f:c[f] for f in ['completed_updates','feasible','flow_linear_range','seconds']} for k,c in cases.items()},'decision':decision},indent=2))
    return result


if __name__=='__main__':
    import sys
    {'prepare':prepare,'run':run_cases,'analyze':analyze}[sys.argv[1]](sys.argv[2])
