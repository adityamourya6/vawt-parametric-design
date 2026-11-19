"""Developed-state CFL damping discriminator with an immutable cached control."""
import gzip
import json
import math
from pathlib import Path
import re
import shutil
from statistics import mean
from aero.e387_cfl200_residuals import SOURCE,protected as protect_source
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.e387_scalar_limiter_probe import options_text
from aero.e387_trailing_edge_audit import alternation
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY

CONTROL=Path('output/e387_scalar_limiter/20261119/matched10/none')
EXPORT=Path('output/e387_cfl200_residuals/20261119/end602')
AUDIT=Path('output/e387_trailing_edge_audit/20261119/end602/analysis.json')


def configuration(text):
    cfg=options_text(text)
    for k,v in {'CFL_NUMBER':'200.0','ITER':'10','OUTPUT_WRT_FREQ':'10','MUSCL_TURB':'YES',
                'SLOPE_LIMITER_TURB':'NONE','LINEAR_SOLVER_ITER':'200','LINEAR_SOLVER_ERROR':'1E-6'}.items():
        if cfg.get(k)!=v:raise ValueError('Cached control differs: '+k)
    out,n=re.subn(r'^CFL_NUMBER\s*=.*$','CFL_NUMBER= 20.0',text,flags=re.M)
    if n!=1:raise ValueError('Missing/duplicate CFL')
    return out


def screens(control,candidate):
    if len(control)!=10 or len(candidate)!=10:raise ValueError('Ten finite records required')
    changes={key:mean(v[key] for v in candidate[-3:])-mean(v[key] for v in control[-3:])
             for key in ['rms[Rho]','rms[LM_1]','rms[LM_2]']}
    amplitudes={key:{label:alternation([v[key] for v in rows])['alternating_peak_to_peak']
                     for label,rows in [('control',control),('candidate',candidate)]} for key in ['rms[Rho]','CD']}
    ratios={key:v['candidate']/v['control'] if v['control']>1e-12 else None for key,v in amplitudes.items()}
    damping=all(v is not None and v<=.5 for v in ratios.values())
    safeguards=changes['rms[Rho]']<=.05 and changes['rms[LM_1]']<=.10 and changes['rms[LM_2]']<=.10
    density_progress=changes['rms[Rho]']<=-.05
    return {'alternating_peak_to_peak':amplitudes,'candidate_to_control_amplitude_ratios':ratios,
            'last_three_mean_log_rms_differences':changes,'damping_screen_passed':damping,
            'residual_safeguards_passed':safeguards,'density_progress_screen_passed':density_progress}


def prepare(destination):
    protect_source(EXPORT)
    verified=json.loads((CONTROL.parent/'analysis.json').read_text())
    if not verified['paired_feasibility_passed'] or not verified['control_first_record_exact_replay']:raise ValueError('Verified cached control required')
    if binary_hash(CONTROL/'restart_input.dat')!=binary_hash(SOURCE/'restart_flow.dat'):raise ValueError('Cached native start differs')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('mesh.su2\n')
    files=['case.cfg','history.csv','restart_input.dat','restart_flow.dat','surface_flow.vtk','run.json','mesh.su2.gz']
    spec={'source':str(SOURCE),'control':str(CONTROL),'source_lineage':602,'updates':10,'threads':1,'timeout_s':600,
        'control_sha256':{n:binary_hash(CONTROL/n) for n in files},
        'source_sha256':{n:binary_hash(SOURCE/n) for n in ['restart_flow.dat','case.cfg','history.csv','run.json','mesh.su2.gz']},
        'control_analysis_sha256':binary_hash(CONTROL.parent/'analysis.json'),'audit_sha256':binary_hash(AUDIT),
        'executable_sha256':EXPECTED_BINARY,'mesh_sha256':json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2'],
        'hypothesis':'At the developed native602 state, decreasing fixed CFL200 to20 damps the observed short alternating component without changing the spatial operator. This does not test a physical oscillation or isolate mesh gradation as a cause.',
        'execution':'Use immutable verified cached CFL200 control, run only CFL20 from identical native602. No timing or matched-physical-time comparison; ten pseudo-updates per branch.',
        'feasibility':'Ten finite consecutive candidate records; zero flow/SST/LM linear-target misses; fixed CFL20; identical start and mesh; only CFL_NUMBER differs from cached control; finite/sign native612 and exact base/numbered wall/native identities. First Min/Max DT ratios must match0.1 within1e-8 relative.',
        'damping_screen':'Both density-logRMS and CD fitted alternating peak-to-peak amplitudes over all ten records <=50% of cached control, using the already tested linear-trend-plus-alternating regression. A control amplitude<=1e-12 is non-identifiable and cannot pass.',
        'residual_safeguards':'Last-three candidate-minus-control mean logRMS <=+0.05 density, <=+0.10 gamma and <=+0.10 transition-Re.',
        'further_run_screen':'Feasibility, damping and safeguards plus a density mean logRMS improvement of at least0.05. All are prospective engineering triage, not replacements for original stationarity/physical criteria. No automatic long extension even if passed.',
        'stop_rule':'Existing nonfinite/malformed/five-consecutive-inner-miss guard, solver failure,10 updates or600 seconds. Any single inner miss rejects feasibility.',
        'limits':'Smaller pseudo-steps can trivially damp motion; reduced alternation does not demonstrate faster convergence, removal of slow drift, physical accuracy or mesh causation. No production setting, coefficients or optimizer labels released.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    (root/'input.cfg').write_text(configuration((CONTROL/'case.cfg').read_text()))
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((CONTROL/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh differs')
    protected(root)


def protected(destination):
    spec=json.loads((Path(destination)/'experiment.json').read_text());checks={}
    for prefix,folder,key in [('control',CONTROL,'control_sha256'),('source',SOURCE,'source_sha256')]:
        checks.update({prefix+'/'+n:binary_hash(folder/n)==sha for n,sha in spec[key].items()})
    checks['audit']=binary_hash(AUDIT)==spec['audit_sha256']
    checks['control_analysis']=binary_hash(CONTROL.parent/'analysis.json')==spec['control_analysis_sha256']
    if not all(checks.values()):raise ValueError('Protected source/control changed')
    protect_source(EXPORT)
    return checks


def run_case(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());protected(root)
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh differs')
    if (root/'input.cfg').read_text()!=configuration((CONTROL/'case.cfg').read_text()):raise ValueError('Prepared config changed')
    r=run(EXECUTABLE,root/'input.cfg',root/'mesh.su2',root/'cfl20',iterations=10,threads=1,timeout_s=600,
          restart_source=SOURCE/'restart_flow.dat',iteration_offset=602,history_fields=HISTORY,stop_condition=history_guard)
    shutil.copyfile(CONTROL/'mesh.su2.gz',root/'cfl20/mesh.su2.gz')
    print(r['status'],flush=True)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());folder=root/'cfl20'
    batch=json.loads((folder/'run.json').read_text());error=None;state=None;same={}
    try:rows=read_history(folder/'history.csv')
    except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:rows=[];error=str(exc)
    control=read_history(CONTROL/'history.csv');a,b=options(CONTROL/'case.cfg'),options(folder/'case.cfg')
    changed=sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k))
    if changed!=['CFL_NUMBER'] or b['CFL_NUMBER']!='20.0':raise ValueError('Unexpected paired setting')
    if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Native start differs')
    complete=batch['status']=='batch_completed' and len(rows)==10
    if complete:
        try:
            state=snapshot(folder,9,602)
            same={'restart':binary_hash(folder/'restart_flow.dat')==state['restart']['sha256'],
                  'wall':binary_hash(folder/'surface_flow.vtk')==state['wall_sha256']}
        except (ValueError,FileNotFoundError) as exc:error=str(exc)
    misses={k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    ratios={k:rows[0][k]/control[0][k] for k in ['Min DT','Max DT']} if rows else {}
    ratio_ok=bool(ratios) and all(abs(v/.1-1)<=1e-8 for v in ratios.values())
    fixed=bool(rows) and all(v['Min CFL']==20 and v['Max CFL']==20 for v in rows)
    finite=bool(rows) and all(all(math.isfinite(v) for v in row.values()) for row in rows)
    feasible=bool(complete and finite and fixed and [v['Inner_Iter'] for v in rows]==list(range(10)) and
                  state and all(state['state_sign_checks'].values()) and all(same.values()) and not any(misses.values()) and ratio_ok)
    result_screen=screens(control,rows) if len(rows)==10 else None
    exploratory={}
    for label,history in [('control',control),('candidate',rows)]:
        exploratory[label]={}
        for key in ['rms[Rho]','CD']:
            diffs=[history[i+1][key]-history[i][key] for i in range(len(history)-1)]
            exploratory[label][key]={'increment_sign_reversals':sum(diffs[i]*diffs[i-1]<0 for i in range(1,len(diffs))),
                'possible_sign_reversals':max(0,len(diffs)-1),'strictly_decreasing':bool(diffs) and all(v<0 for v in diffs)}
    r={'status':batch['status'],'completed_updates':len(rows),'stop_reason':batch.get('stop_reason'),'analysis_error':error,
        'paired_config_difference':changed,'inner_misses':misses,'first_dt_ratios':ratios,'first_dt_scaling_verified':ratio_ok,
        'fixed_cfl_verified':fixed,'finite_history':finite,'candidate_state':state,'base_equals_numbered':same,
        'feasibility_passed':feasible,'screens':result_screen,'history_screen':assess(rows),
        'exploratory_increment_shapes':exploratory,
        'exploratory_shape_scope':'Post-run diagnostic, not an altered acceptance gate. Linear-detrended alternating projection can absorb curved startup drift; inspect raw increments before interpreting it as an oscillation.',
        'candidate_warrants_further_test':bool(feasible and result_screen and all(result_screen[k] for k in
             ['damping_screen_passed','residual_safeguards_passed','density_progress_screen_passed'])),
        'protected':protected(root),'candidate_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,
        'physical_frequency_identified':False,'root_cause_established':False,'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['feasibility_passed','screens','candidate_warrants_further_test']},indent=2))
    return r


if __name__=='__main__':
    import sys
    {'prepare':prepare,'run':run_case,'analyze':analyze}[sys.argv[1]](sys.argv[2])
