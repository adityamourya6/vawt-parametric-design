"""Registered short matched-start CFL probe; no aerodynamic promotion."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
from aero.e387_nearwall_audit import SOURCE
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_cfl_comparison import diagnostics
from aero.e387_preconditioned_long import history_guard,monitor
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

AUDIT=Path('output/e387_flow_step_audit/20261117/audit.json')


def campaign(destination):
    spec=json.loads(AUDIT.read_text());trial=spec['trial'];root=Path(destination)
    if any(binary_hash(SOURCE/name)!=sha for name,sha in spec['source_sha256'].items()):raise ValueError('Source changed')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    batch=json.loads((SOURCE/'run.json').read_text())
    if binary_hash(mesh)!=batch['input_sha256']['mesh.su2']:raise ValueError('Mesh changed')
    spec.update({'audit_sha256':binary_hash(AUDIT),'executable_sha256':EXPECTED_BINARY,'mesh_sha256':binary_hash(mesh)})
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    results={}
    for label,cfl in trial['cases'].items():
        text,n=re.subn(r'^CFL_NUMBER\s*=.*$',f'CFL_NUMBER= {cfl}',(SOURCE/'case.cfg').read_text(),flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate flow CFL')
        config=root/(label+'_input.cfg');config.write_text(text)
        print(f'Running {label}: {trial["updates_each"]} updates from lineage 1409',flush=True)
        start=time.perf_counter()
        outcome=run(EXECUTABLE,config,mesh,root/label,iterations=trial['updates_each'],
                    threads=trial['threads'],timeout_s=trial['timeout_s_each'],
                    restart_source=SOURCE/'restart_flow.dat',iteration_offset=1409,
                    history_fields=HISTORY,stop_condition=history_guard)
        elapsed=time.perf_counter()-start
        folder=root/label;shutil.copyfile(SOURCE/'mesh.su2.gz',folder/'mesh.su2.gz')
        result={'status':outcome['status'],'stop_reason':outcome.get('stop_reason'),
                'wall_seconds_including_import_output':elapsed,'monitor':monitor(folder),
                'limited_numerical_checks_passed':False,'qualified_coefficients':None}
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Initial state differs')
        if outcome['status']=='batch_completed':
            rows=read_history(folder/'history.csv')
            if len(rows)!=trial['updates_each'] or any(r['Min CFL']!=cfl or r['Max CFL']!=cfl for r in rows):raise ValueError('Wrong count/CFL')
            result['linear_target_misses']={key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
            result['flow_iteration_range']=[min(r['Linear_Solver_Iterations'] for r in rows),max(r['Linear_Solver_Iterations'] for r in rows)]
            result['diagnostics']=diagnostics(rows);result['history_screen']=assess(rows)
            result['endpoint']=snapshot(folder,trial['updates_each']-1,1409)
            result['base_equals_numbered']={
                'restart':binary_hash(folder/'restart_flow.dat')==result['endpoint']['restart']['sha256'],
                'wall':binary_hash(folder/'surface_flow.vtk')==result['endpoint']['wall_sha256']}
            result['wall_changes_from_source']=wall_comparison(SOURCE/'surface_flow.vtk',folder/'surface_flow.vtk')
            result['limited_numerical_checks_passed']=not any(result['linear_target_misses'].values()) and all(result['endpoint']['state_sign_checks'].values()) and all(result['base_equals_numbered'].values())
        results[label]=result
        (root/(label+'_analysis.json')).write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k in ['status','stop_reason','wall_seconds_including_import_output','limited_numerical_checks_passed','linear_target_misses','flow_iteration_range']}),flush=True)
    a,b=options(root/'cfl2/case.cfg'),options(root/'cfl5/case.cfg')
    diff={k:{'cfl2':a.get(k),'cfl5':b.get(k)} for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    if diff!={'CFL_NUMBER':{'cfl2':'2.0','cfl5':'5.0'}}:raise ValueError('Unexpected paired changes')
    source=options(SOURCE/'case.cfg')
    if {k for k in a.keys()|source.keys() if a.get(k)!=source.get(k)}!={'ITER'}:raise ValueError('Control differs beyond budget')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()) or binary_hash(AUDIT)!=spec['audit_sha256']:raise ValueError('Source/audit changed')
    report={'cases':results,'paired_option_differences':diff,'source_preserved':preserved,
            'candidate_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Twenty-update coupled numerical probe, insufficient for original convergence gate. No physical-time equivalence, cause, polar or optimization-label release.'}
    if all(r['status']=='batch_completed' for r in results.values()):
        report['wall_candidate_vs_control']=wall_comparison(root/'cfl2/surface_flow.vtk',root/'cfl5/surface_flow.vtk')
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
