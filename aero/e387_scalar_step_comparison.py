"""Matched shared SST/LM pseudo-step sensitivity; no physical promotion."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard,PROTECTED
from aero.e387_cfl_comparison import diagnostics
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

SOURCE=Path('output/e387_checkpoint_continuation/20261116/block01/run')
AUDIT=Path('output/e387_scalar_step_audit/20261116/audit.json')
CASES=[('r1',1.),('r2',2.)]


def force_components(path):
    """Parse aggregate printed coefficients; keep six-decimal precision explicit."""
    text=Path(path).read_text();result={};number=r'([-+0-9.eE]+)'
    for key in ['CL','CD','CMz']:
        pattern=(r'^Total '+key+r':\s*'+number+r'\s*\| Pressure\s*\([^)]*\):\s*'+number+
                 r'\s*\| Friction\s*\([^)]*\):\s*'+number+r'\s*\| Momentum\s*\([^)]*\):\s*'+number)
        match=re.search(pattern,text,re.MULTILINE)
        if not match:raise ValueError('Missing aggregate force breakdown '+key)
        values=dict(zip(['total','pressure','friction','momentum'],map(float,match.groups())))
        if abs(values['total']-sum(values[k] for k in ['pressure','friction','momentum']))>4e-6:raise ValueError('Printed force components do not sum')
        result[key]=values
    return result


def compare(root):
    root=Path(root);spec=json.loads((root/'experiment.json').read_text());cases={}
    for label,factor in CASES:
        folder=root/label;batch=json.loads((folder/'run.json').read_text())
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Branch start differs')
        case={'batch_status':batch['status'],'stop_reason':batch.get('stop_reason'),'scalar_factor':factor,
              'limited_numerical_checks_passed':False,'qualified_coefficients':None}
        if batch['status']=='batch_completed':
            rows=read_history(folder/'history.csv')
            if len(rows)!=100 or not all(r['Min CFL']==2 and r['Max CFL']==2 for r in rows):raise ValueError('Wrong count/flow CFL')
            case.update({'diagnostics':diagnostics(rows),'history_screen':assess(rows),
                         'residual_ten_means':{key:{'first':sum(r[key] for r in rows[:10])/10.,'last':sum(r[key] for r in rows[-10:])/10.} for key in ['rms[Rho]','rms[k]','rms[w]','rms[LM_1]','rms[LM_2]']},
                         'linear_target_misses':{key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
                         'flow_iterations_range':[min(r['Linear_Solver_Iterations'] for r in rows),max(r['Linear_Solver_Iterations'] for r in rows)]})
            try:
                case['force_components']=force_components(folder/'forces_breakdown.dat')
                case['endpoint']=snapshot(folder,99,1309)
                case['base_equals_numbered']={'restart':binary_hash(folder/'restart_flow.dat')==case['endpoint']['restart']['sha256'],
                                              'wall':binary_hash(folder/'surface_flow.vtk')==case['endpoint']['wall_sha256']}
                case['wall_changes_from_source']=wall_comparison(SOURCE/'surface_flow.vtk',folder/'surface_flow.vtk')
                case['limited_numerical_checks_passed']=not any(case['linear_target_misses'].values()) and all(case['endpoint']['state_sign_checks'].values()) and all(case['base_equals_numbered'].values())
            except (ValueError,FileNotFoundError) as exc:case['endpoint_error']=str(exc)
        cases[label]=case
    a,b=options(root/'r1/case.cfg'),options(root/'r2/case.cfg')
    differences={k:{'r1':a.get(k),'r2':b.get(k)} for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    if differences!={'CFL_REDUCTION_TURB':{'r1':'1.0','r2':'2.0'}}:raise ValueError('Coupled setting changes')
    before=options(SOURCE/'case.cfg')
    if {k for k in before.keys()|a.keys() if before.get(k)!=a.get(k)}!={'ITER'}:raise ValueError('Control differs beyond budget')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()) or binary_hash(AUDIT)!=spec['audit_sha256']:raise ValueError('Source/audit changed')
    report={'cases':cases,'paired_option_differences':differences,'source_preserved':preserved,'audit_preserved':True,
            'candidate_minus_control_final_ten_log_means':None,'wall_candidate_vs_control':None,
            'force_trace_max_absolute_differences':None,
            'candidate_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Shared SST and LM numerical-step change, not an isolated LM effect or physical-time comparison.100 updates cannot qualify original three100-window screen; lower residuals/state differences do not establish physical accuracy.'}
    if all('diagnostics' in case for case in cases.values()):
        report['candidate_minus_control_final_ten_log_means']={key:cases['r2']['residual_ten_means'][key]['last']-cases['r1']['residual_ten_means'][key]['last'] for key in ['rms[Rho]','rms[k]','rms[w]','rms[LM_1]','rms[LM_2]']}
        left=read_history(root/'r1/history.csv');right=read_history(root/'r2/history.csv')
        report['force_trace_max_absolute_differences']={key:max(abs(a[key]-b[key]) for a,b in zip(left,right)) for key in ['CL','CD','CMz']}
    if all('wall_changes_from_source' in case for case in cases.values()):
        report['wall_candidate_vs_control']=wall_comparison(root/'r1/surface_flow.vtk',root/'r2/surface_flow.vtk')
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n');return report


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/r1/mesh.su2\n/r2/mesh.su2\n')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    audit=json.loads(AUDIT.read_text());previous=json.loads((SOURCE.parent/'analysis.json').read_text())
    if binary_hash(SOURCE/'case.cfg')!=audit['case_sha256'] or binary_hash(SOURCE/'restart_flow.dat')!=audit['checkpoint_sha256']:raise ValueError('Audited source changed')
    if binary_hash(SOURCE/'restart_flow.dat')!=previous['snapshots'][-1]['restart']['sha256'] or any(previous['linear_target_misses'].values()):raise ValueError('Source state/targets differ')
    batch=json.loads((SOURCE/'run.json').read_text());mesh=root/'mesh.su2'
    mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=batch['input_sha256']['mesh.su2']:raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'source_sha256':{name:binary_hash(SOURCE/name) for name in PROTECTED},'audit_sha256':binary_hash(AUDIT),
          'executable_sha256':EXPECTED_BINARY,'mesh_sha256':binary_hash(mesh),'source_completed_updates':1309,
          **audit['trial'],'hypothesis':audit['hypothesis'],'limits':audit['limits']}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    for label,factor in CASES:
        text,count=re.subn(r'^CFL_REDUCTION_TURB\s*=.*$',f'CFL_REDUCTION_TURB= {factor}',(SOURCE/'case.cfg').read_text(),flags=re.MULTILINE)
        if count!=1:raise ValueError('Scalar factor missing/duplicated')
        config=root/(label+'_input.cfg');config.write_text(text)
        print(f'Running100 matched updates: shared scalar factor{factor}',flush=True)
        start=time.perf_counter()
        result=run(EXECUTABLE,config,mesh,root/label,iterations=100,threads=1,timeout_s=900,
                   restart_source=SOURCE/'restart_flow.dat',iteration_offset=1309,history_fields=HISTORY,stop_condition=history_guard)
        (root/label/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output':time.perf_counter()-start},indent=2)+'\n')
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz');print(label+': '+result['status'],flush=True)
        if result['status']=='batch_completed':
            from aero.plot_su2_convergence import plot
            plot(root/label)
    report=compare(root)
    print(json.dumps({'cases':{k:{key:v for key,v in case.items() if key in ['batch_status','stop_reason','limited_numerical_checks_passed','linear_target_misses','flow_iterations_range']} for k,case in report['cases'].items()},
                      'candidate_minus_control_final_ten_log_means':report['candidate_minus_control_final_ten_log_means']},indent=2))


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
