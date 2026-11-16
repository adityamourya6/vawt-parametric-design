"""Single bounded CFL2 candidate against an immutable cached CFL1 control."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
import numpy as np
from aero.e387_cfl_comparison import diagnostics
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_measured_convergence/20261115/block01')
CONTROL=Path('output/e387_cfl_comparison/20261115/matched100/cfl1')
KEYS=['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]']


def matched_budget(control,candidate):
    if len(control)!=100 or len(candidate)!=100:raise ValueError('Expected two100-update histories')
    return {'nominal_sum_cfl':100.,'control_updates':100,'candidate_updates':50,
            'endpoint_fields':{key:{'control':control[99][key],'candidate':candidate[49][key],
                                    'candidate_minus_control':candidate[49][key]-control[99][key]} for key in KEYS},
            'limits':'Nominal sum(CFL) only; not physical time or exactly matched spatial local steps. No candidate50 checkpoint was exported.'}


def analyze(root):
    root=Path(root);folder=root/'cfl2';spec=json.loads((root/'experiment.json').read_text())
    batch=json.loads((folder/'run.json').read_text());rows=read_history(folder/'history.csv');control=read_history(CONTROL/'history.csv')
    if batch['status']!='batch_completed' or len(rows)!=100:raise ValueError('Candidate incomplete')
    before,after=options(CONTROL/'case.cfg'),options(folder/'case.cfg')
    differences={key:{'control':before.get(key),'candidate':after.get(key)} for key in before.keys()|after.keys() if before.get(key)!=after.get(key)}
    if set(differences)!={'CFL_NUMBER'}:raise ValueError('Unexpected paired configuration changes')
    if binary_hash(folder/'restart_input.dat')!=spec['source_restart_sha256']:raise ValueError('Candidate initial state differs')
    _,wall=read_surface(folder/'surface_flow.vtk')
    checkpoint=inspect_restart(folder/'restart_flow.dat',spec['mesh_points'])
    ranges=checkpoint['field_ranges']
    checks={'positive_density':ranges['Density'][0]>0,'positive_energy_density':ranges['Energy'][0]>0,
            'nonnegative_tke':ranges['Turb_Kin_Energy'][0]>=0,'positive_omega':ranges['Omega'][0]>0,
            'positive_transition_reynolds':ranges['LM_Re_t'][0]>0,
            'positive_wall_pressure':bool(np.all(wall['Pressure']>0)),
            'positive_wall_temperature':bool(np.all(wall['Temperature']>0))}
    report={'candidate_diagnostics':diagnostics(rows),'control_diagnostics':diagnostics(control),
            'candidate_history_screen':assess(rows),'control_history_screen':assess(control),
            'config_differences':differences,'nominal_budget':matched_budget(control,rows),
            'initial_local_step_candidate_over_control':{key:rows[0][key]/control[0][key] for key in ['Min DT','Max DT']},
            'linear_target_misses':{key:sum(row[key]>-6 for row in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
            'state_sign_checks':checks,'finite_checkpoint':checkpoint,
            'max_y_plus':float(wall['Y_Plus'].max()),'wall_from_initial':wall_comparison(SOURCE/'run/surface_flow.vtk',folder/'surface_flow.vtk'),
            'wall_vs_control_equal_updates':wall_comparison(CONTROL/'surface_flow.vtk',folder/'surface_flow.vtk'),
            'source_preserved':binary_hash(SOURCE/'run/restart_flow.dat')==spec['source_restart_sha256'],
            'control_case_preserved':binary_hash(CONTROL/'case.cfg')==spec['control_case_sha256'],
            'control_history_preserved':binary_hash(CONTROL/'history.csv')==spec['control_history_sha256'],
            'candidate_promoted':False,'aerodynamic_validated':False,'actual_design_eligible':False,'qualified_coefficients':None,
            'limits':'Short startup-acceleration diagnostic. Faster change is not proximity to truth; no convergence gate relaxed and no physical benchmark/polar promotion.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/cfl2/mesh.su2\n')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Pinned executable differs')
    source=json.loads((SOURCE/'assessment.json').read_text());previous=json.loads((SOURCE/'experiment.json').read_text())
    checkpoint=SOURCE/'run/restart_flow.dat'
    if binary_hash(checkpoint)!=source['restart']['sha256']:raise ValueError('Source checkpoint differs')
    cached=json.loads((CONTROL/'run.json').read_text())
    if cached['status']!='batch_completed' or cached['history_rows']!=100 or cached['restart']['sha256']!=source['restart']['sha256'] or cached['executable_sha256']!=EXPECTED_BINARY:
        raise ValueError('Cached control does not match candidate start/executable')
    for name in ['case.cfg','restart_input.dat']:
        if binary_hash(CONTROL/name)!=cached['input_sha256'][name]:raise ValueError('Cached control input differs')
    packed=SOURCE/'run/mesh.su2.gz';mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(mesh)!=previous['mesh_sha256'] or cached['input_sha256']['mesh.su2']!=previous['mesh_sha256']:raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'control':str(CONTROL),'source_restart_sha256':source['restart']['sha256'],
          'mesh_sha256':previous['mesh_sha256'],'mesh_points':previous['mesh_points'],
          'control_case_sha256':binary_hash(CONTROL/'case.cfg'),'control_history_sha256':binary_hash(CONTROL/'history.csv'),
          'candidate_cfl':2.,'control_cfl':1.,'source_completed_updates':301,'candidate_updates':100,
          'threads':1,'linear_cap':20,'timeout_seconds':600,'executable_sha256':EXPECTED_BINARY,
          'hypothesis':'Unsettled wall/region states and similar CFL-budget force progress motivate one conservative acceleration candidate, not calibration to measurements',
          'diagnostics':'Finite/sign checks, full force/residual/linear histories, wall states, equal-update and nominal-budget comparisons',
          'limits':'Control reused from exact immutable prior run; timings not a fresh simultaneous speed benchmark. Original convergence policy remains unchanged.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    text,count=re.subn(r'^CFL_NUMBER\s*=.*$','CFL_NUMBER= 2.0',(CONTROL/'case.cfg').read_text(),flags=re.MULTILINE)
    if count!=1:raise ValueError('CFL option absent/duplicated')
    config=root/'input.cfg';config.write_text(text)
    print('Running fixed CFL2: 100 updates from the identical301-update checkpoint',flush=True)
    start=time.perf_counter()
    result=run(EXECUTABLE,config,mesh,root/'cfl2',iterations=100,threads=1,timeout_s=600,
               restart_source=checkpoint,iteration_offset=301,history_fields=HISTORY)
    (root/'cfl2/timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output':time.perf_counter()-start},indent=2)+'\n')
    shutil.copyfile(packed,root/'cfl2/mesh.su2.gz')
    if result['status']!='batch_completed':raise RuntimeError('Candidate failed; retained for investigation')
    report=analyze(root)
    print(json.dumps({'linear_target_misses':report['linear_target_misses'],'state_sign_checks':report['state_sign_checks'],
                      'history_screen':report['candidate_history_screen'],'qualified_coefficients':None},indent=2))


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
