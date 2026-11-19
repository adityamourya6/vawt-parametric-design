"""Four-update output-only replay and pressure/tangential traction diagnostics."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import urllib.request
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2,boundary_loop
from aero.e387_cfl200_residuals import SOURCE as ORIGINAL
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_developed_cfl_probe import protected as protect_prior
from aero.e387_nearwall_audit import boundary_geometry,coefficients,SOURCE_URL,SOURCE_HASH
from aero.e387_preconditioned_long import history_guard
from aero.e387_scalar_limiter_probe import options_text
from aero.e387_scalar_step_comparison import force_components
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_wall_probe import read_surface

PRIOR=Path('output/e387_developed_cfl/20261119/matched10')
SOURCE=PRIOR/'cfl20'


def configuration(text,updates=4):
    if updates not in (4,5):raise ValueError('Unregistered replay budget')
    cfg=options_text(text)
    for k,v in {'CFL_NUMBER':'20.0','ITER':'10','OUTPUT_WRT_FREQ':'10','WRT_RESTART_OVERWRITE':'NO','WRT_SURFACE_OVERWRITE':'NO'}.items():
        if cfg.get(k)!=v:raise ValueError('Pinned control differs: '+k)
    for k,v in [('ITER',str(updates)),('OUTPUT_WRT_FREQ','1')]:
        text,n=re.subn(r'^'+k+r'\s*=.*$',k+'= '+v,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+k)
    return text


def prepare(destination,updates=4):
    protect_prior(PRIOR)
    if not json.loads((PRIOR/'analysis.json').read_text())['feasibility_passed']:raise ValueError('Verified control required')
    if binary_hash(SOURCE/'restart_input.dat')!=binary_hash(ORIGINAL/'restart_flow.dat'):raise ValueError('Native602 differs')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('mesh.su2\n')
    cache=Path.home()/'AppData/Local/Temp/vawt_su2_860_audit/CFVMFlowSolverBase.inl'
    raw=cache.read_bytes() if cache.exists() else urllib.request.urlopen(SOURCE_URL,timeout=30).read()
    if hashlib.sha256(raw).hexdigest()!=SOURCE_HASH:raise ValueError('Tagged force source differs')
    spec={'source':str(SOURCE),'source_lineage':602,'updates':updates,'threads':1,'timeout_s':300,
        'source_sha256':{n:binary_hash(SOURCE/n) for n in ['case.cfg','history.csv','restart_input.dat','mesh.su2.gz','surface_flow.vtk','forces_breakdown.dat','run.json']},
        'prior_analysis_sha256':binary_hash(PRIOR/'analysis.json'),'executable_sha256':EXPECTED_BINARY,
        'mesh_sha256':json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2'],
        'tagged_force_source':{'url':SOURCE_URL,'sha256':SOURCE_HASH,'line_ranges':[(2165,2176),(2233,2242),(2260,2277),(2455,2480),(2575,2613),(2625,2640),(2704,2732)]},
        'purpose':'Locate pressure/tangential-Cf/remainder contributions to alternating drag using per-update wall exports, without numerical or physical setting changes.',
        'acceptance':'Exact first-four cached history replay, zero inner misses, four finite/sign snapshots, exact native602 input, identical numerical settings except budget/output cadence, final base/numbered identities and unchanged inputs. Pressure reintegration and final printed pressure coefficients must agree within1e-6 absolute for CL/CD/CMz; final total history must match printed totals within1e-6.',
        'stop_rule':'Existing nonfinite/malformed/five-consecutive-inner-miss guard, solver error, four updates or300 seconds. Any single miss rejects numerical integrity. No extension.',
        'limits':'Diagnostic replay only. Pressure/Cf exported storage stages and full viscous normal traction require care. Total-minus-pressure-minus-tangential-Cf is a remainder, not independently measured normal traction. Four updates cannot qualify stationarity or physical oscillation.'}
    if updates==5:
        old=Path('output/e387_wall_force_replay/20261119/replay4')
        spec['expected_snapshot_indices']=[1,2,3,4]
        spec['coverage_amendment']='Original four-update run missed snapshot0 and fails its registered four-state coverage. Five-update replay explicitly requires four consecutive snapshots1-4, exact cached first-five history and exact shared original snapshots1-3. This does not retrospectively pass the original coverage gate.'
        names=['experiment.json','analysis.json','run/history.csv']+[f'run/{kind}_{i:06d}.{ext}' for kind,ext in [('restart_flow','dat'),('surface_flow','vtk')] for i in [1,2,3]]
        spec['prior_replay']=str(old);spec['prior_replay_sha256']={n:binary_hash(old/n) for n in names}
        spec['acceptance']='Five finite consecutive exact cached history records; four finite/sign snapshots1-4; original snapshots1-3 byte-identical; native602 unchanged; only budget/output cadence changed; zero inner misses, final identities and1e-6 final pressure/total force agreement.'
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    (root/'input.cfg').write_text(configuration((SOURCE/'case.cfg').read_text(),updates))
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh differs')


def protected(destination):
    spec=json.loads((Path(destination)/'experiment.json').read_text());protect_prior(PRIOR)
    checks={n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    checks['prior_analysis']=binary_hash(PRIOR/'analysis.json')==spec['prior_analysis_sha256']
    if 'prior_replay_sha256' in spec:
        checks.update({'prior_replay/'+n:binary_hash(Path(spec['prior_replay'])/n)==sha for n,sha in spec['prior_replay_sha256'].items()})
    if not all(checks.values()):raise ValueError('Protected source changed')
    return checks


def run_case(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());protected(root)
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh differs')
    if (root/'input.cfg').read_text()!=configuration((SOURCE/'case.cfg').read_text(),spec['updates']):raise ValueError('Prepared config differs')
    r=run(EXECUTABLE,root/'input.cfg',root/'mesh.su2',root/'run',iterations=spec['updates'],threads=1,timeout_s=300,
          restart_source=SOURCE/'restart_input.dat',iteration_offset=602,history_fields=HISTORY,stop_condition=history_guard)
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/'run/mesh.su2.gz');print(r['status'],flush=True)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());folder=root/'run'
    batch=json.loads((folder/'run.json').read_text());rows=read_history(folder/'history.csv')
    if batch['status']!='batch_completed' or len(rows)!=spec['updates']:raise ValueError('Replay incomplete; preserve evidence')
    replay=rows==read_history(SOURCE/'history.csv')[:spec['updates']]
    a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
    if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!={'ITER','OUTPUT_WRT_FREQ'}:raise ValueError('Unexpected setting change')
    if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_input.dat']:raise ValueError('Native input differs')
    if binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Mesh differs')
    mesh,_,markers=read_su2(root/'mesh.su2');poly=boundary_loop(mesh,markers['Airfoil'])
    normals,weights,_=boundary_geometry(poly);cfg=options(folder/'case.cfg');alpha=np.deg2rad(float(cfg['AOA']))
    origin=[float(cfg['REF_ORIGIN_MOMENT_X']),float(cfg['REF_ORIGIN_MOMENT_Y'])];ref=float(cfg['REF_AREA']);length=float(cfg['REF_LENGTH'])
    records=[];arrays={'wall_xy':poly};states=[]
    indices=sorted(int(p.stem.rsplit('_',1)[1]) for p in folder.glob('restart_flow_*.dat'))
    expected=spec.get('expected_snapshot_indices',[0,1,2,3])
    for index in indices:
        state=snapshot(folder,index,602);states.append(state)
        points,f=read_surface(folder/f'surface_flow_{index:06d}.vtk');distance,mapping=cKDTree(points[:,:2]).query(poly)
        if distance.max()>1e-6 or len(np.unique(mapping))!=len(poly) or len(points)!=len(poly):raise ValueError('Wall mapping differs')
        cp=f['Pressure_Coefficient'][mapping];cf=f['Skin_Friction_Coefficient'][mapping,:2]
        pf=-cp[:,None]*normals/ref;tf=cf*weights[:,None]/ref
        pressure=coefficients(poly,pf,alpha,origin,length);tangent=coefficients(poly,tf,alpha,origin,length)
        remainder={k:rows[index][k]-pressure[k]-tangent[k] for k in ['CL','CD','CMz']}
        records.append({'lineage':603+index,'history_total':{k:rows[index][k] for k in ['CL','CD','CMz']},
            'pressure':pressure,'tangential_cf':tangent,'remainder':remainder,
            'wall_sha256':binary_hash(folder/f'surface_flow_{index:06d}.vtk')})
        arrays['pressure_drag_'+str(index)]=pf[:,0]*np.cos(alpha)+pf[:,1]*np.sin(alpha)
        arrays['tangential_drag_'+str(index)]=tf[:,0]*np.cos(alpha)+tf[:,1]*np.sin(alpha)
    printed=force_components(folder/'forces_breakdown.dat')
    pressure_error={k:records[-1]['pressure'][k]-printed[k]['pressure'] for k in ['CL','CD','CMz']}
    total_error={k:rows[-1][k]-printed[k]['total'] for k in ['CL','CD','CMz']}
    force_ok=max(map(abs,pressure_error.values()))<=1e-6 and max(map(abs,total_error.values()))<=1e-6
    misses={k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    same={'restart':binary_hash(folder/'restart_flow.dat')==states[-1]['restart']['sha256'],
          'wall':binary_hash(folder/'surface_flow.vtk')==records[-1]['wall_sha256']}
    shared={}
    if 'prior_replay_sha256' in spec:
        shared={n:binary_hash(folder/Path(n).name)==sha for n,sha in spec['prior_replay_sha256'].items() if n.startswith('run/restart_flow_') or n.startswith('run/surface_flow_')}
    available=bool(replay and states and not any(misses.values()) and all(all(s['state_sign_checks'].values()) for s in states) and all(same.values()) and all(shared.values()))
    integrity=bool(available and indices==expected)
    changes=[]
    for left,right in zip(records,records[1:]):
        changes.append({'from':left['lineage'],'to':right['lineage'],**{k:right[k]['CD']-left[k]['CD'] for k in ['history_total','pressure','tangential_cf','remainder']}})
    localization=[];x=poly[:,0]
    masks={'front':x<.1,'middle':(x>=.1)&(x<.7),'rear':(x>=.7)&(x<.95),'trailing_edge':x>=.95}
    for left,right in zip(indices,indices[1:]):
        delta=arrays['pressure_drag_'+str(right)]-arrays['pressure_drag_'+str(left)];total_abs=float(abs(delta).sum())
        localization.append({'from':603+left,'to':603+right,'total_absolute_nodal_change':total_abs,
            'regions':{name:{'signed_drag_change':float(delta[mask].sum()),
                'absolute_nodal_change_share':float(abs(delta[mask]).sum()/total_abs) if total_abs else None} for name,mask in masks.items()}})
    np.savez_compressed(root/'wall_drag_contributions.npz',**arrays)
    r={'exact_history_prefix_replay':replay,'numerical_integrity_passed':integrity,'force_reconciliation_passed':force_ok,
       'available_state_checks_passed':available,'snapshot_indices':indices,'expected_snapshot_indices':expected,
       'registered_snapshot_coverage_passed':indices==expected,'shared_original_snapshots_identical':shared,
       'pressure_minus_printed_final':pressure_error,'history_minus_printed_final':total_error,'printed_final':printed,
       'records':records,'drag_increment_decomposition':changes,'snapshots':states,'inner_misses':misses,
       'exploratory_pressure_localization':localization,
       'localization_scope':'Post-run chordwise bins x<.1, .1<=x<.7, .7<=x<.95, x>=.95. Signed contributions can cancel; absolute-change shares are not physical errors, squared residuals or new acceptance gates.',
       'base_equals_numbered':same,'protected':protected(root),'arrays_sha256':binary_hash(root/'wall_drag_contributions.npz'),
       'root_cause_established':False,'physical_frequency_identified':False,'qualified_coefficients':None,
       'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['exact_history_prefix_replay','numerical_integrity_passed','force_reconciliation_passed','pressure_minus_printed_final','drag_increment_decomposition']},indent=2))
    return r


if __name__=='__main__':
    import sys
    {'prepare':prepare,'prepare5':lambda d:prepare(d,5),'run':run_case,'analyze':analyze}[sys.argv[1]](sys.argv[2])
