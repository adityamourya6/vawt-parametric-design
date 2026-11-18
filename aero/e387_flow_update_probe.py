"""Matched flow-update-limit sensitivity and runtime pseudo-time export."""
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
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_late_state_regions import regions
from aero.e387_preconditioned_long import history_guard
from aero.e387_nearwall_audit import boundary_geometry,first_layer_neighbors
from aero.e387_state_evolution import load_state
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_scalar4_probe/20261118/matched20/r1')
CASES={'limit02':.2,'limit10':1.0}


def first_layer_observations(mesh,cells,markers,endpoint):
    cfg=options(SOURCE/'case.cfg')
    if cfg['REF_DIMENSIONALIZATION']!='FREESTREAM_VEL_EQ_MACH':raise ValueError('Unsupported velocity reference')
    earlier_path=Path('output/e387_nearwall_audit/20261117/state1409/analysis.json')
    earlier=json.loads(earlier_path.read_text())
    if earlier['mesh_sha256']!=json.loads((SOURCE.parent/'experiment.json').read_text())['mesh_sha256']:raise ValueError('Earlier sample mesh differs')
    poly=boundary_loop(mesh,markers['Airfoil']);tree=cKDTree(mesh)
    distance,wall_ids=tree.query(poly)
    if distance.max()>1e-12:raise ValueError('Wall map differs')
    velocities={};identities={}
    for label,path in [('source1730',SOURCE/'restart_flow.dat'),('endpoint1733',endpoint)]:
        coords,fields,metadata=load_state(path,len(mesh));distance,mapping=tree.query(coords)
        if distance.max()>1e-10 or len(np.unique(mapping))!=len(mesh):raise ValueError('Native map differs')
        v=np.empty_like(fields['Velocity']);v[mapping]=fields['Velocity'];velocities[label]=v;identities[label]=metadata['sha256']
    normal,weights,tangent=boundary_geometry(poly);neighbors=first_layer_neighbors(cells,markers['Airfoil'])
    alpha=np.deg2rad(float(cfg['AOA']));wind=np.array([np.cos(alpha),np.sin(alpha)]);speed=float(cfg['MACH_NUMBER'])
    chord=float(np.ptp(poly[:,0]));leading=float(poly[:,0].min());samples=[]
    for fraction in [.25,.5,.75]:
        target=leading+fraction*chord;group=np.flatnonzero(abs(poly[:,0]-target)<.01*chord);split=.5*(poly[group,1].min()+poly[group,1].max())
        for side,mask in [('upper',poly[group,1]>split),('lower',poly[group,1]<split)]:
            choices=group[mask];i=int(choices[np.argmin(abs(poly[choices,0]-target))]);node=int(wall_ids[i]);n=normal[i]/weights[i];t=tangent[i].copy()
            if np.dot(t,wind)<0:t=-t
            off=[j for j in neighbors[node] if np.dot(mesh[j]-poly[i],n)>0]
            if not off:raise ValueError('No off-wall neighbor')
            other=min(off,key=lambda j:np.linalg.norm(mesh[j]-poly[i]))
            old=next(s for s in earlier['station_samples'] if s['target_x_fraction']==fraction and s['side']==side)
            if old['wall_node']!=node or old['off_wall_node']!=other:raise ValueError('Earlier station correspondence differs')
            samples.append({'target_x_fraction':fraction,'side':side,'wall_node':node,'off_wall_node':int(other),
                'normal_height':float(np.dot(mesh[other]-poly[i],n)),
                'tangent_velocity_over_freestream':{'earlier1409':old['off_wall_tangent_velocity_over_freestream'],
                    **{label:float(np.dot(v[other]-v[node],t)/speed) for label,v in velocities.items()}}})
    return {'source_sha256':identities,'earlier_audit_sha256':binary_hash(earlier_path),'samples':samples,
        'wall_max_speed':{label:float(np.linalg.norm(v[wall_ids],axis=1).max()) for label,v in velocities.items()},
        'limits':'Matched first-layer nodal samples from saved states, not full boundary-layer profiles, physical time, thickness estimates or a root cause.'}


def configuration(text,limit):
    if limit not in CASES.values():raise ValueError('Undeclared flow limit')
    settings={'ITER':'3','OUTPUT_FILES':'(RESTART, PARAVIEW_ASCII, SURFACE_PARAVIEW_ASCII)',
              'VOLUME_OUTPUT':'(COORDINATES, SOLUTION, PRIMITIVE, RESIDUAL, TIMESTEP)',
              'MAX_UPDATE_FLOW':str(limit)}
    for key,value in settings.items():
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n==0 and key=='MAX_UPDATE_FLOW':text+='\n'+key+'= '+value+'\n'
        elif n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def archive_source(destination):
    files={
        'Common/src/CConfig.cpp':('17cbab1350fe9d5f24cb61e8084d9a21fd7f749b5c1cc6776f148a17bf4ad1bf',[(2064,2072)]),
        'SU2_CFD/src/solvers/CEulerSolver.cpp':('a02047d187aeb4dcd5dffadbce9c21243ace41df79f806e58091b99b3465dc20',[(2539,2578)]),
        'SU2_CFD/src/output/CFlowOutput.cpp':('fc2c8f6915952e543a7f02b42bb757d1006762d896b2a488f6136ab05bd85411',[(1635,1659),(1694,1701)]),
        'SU2_CFD/include/solvers/CFVMFlowSolverBase.inl':('ef228099073057584c196405b674ff8dbf246a3fa325e636e36eff2a423c4e68',[(588,606)]),
        'SU2_CFD/include/solvers/CFVMFlowSolverBase.hpp':('496938310d2c746ad0e31222d23fd9478ab98ced6795f76c8c7ff85aa3f2d063',[(553,570)]),
    }
    records=[]
    for relative,(expected,ranges) in files.items():
        url='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+relative
        data=urllib.request.urlopen(url,timeout=60).read()
        if hashlib.sha256(data).hexdigest()!=expected:raise ValueError('Tagged source differs: '+relative)
        lines=data.decode().splitlines()
        records.append({'url':url,'sha256':expected,'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    Path(destination).write_text(json.dumps({'sources':records,
        'scope':'Tagged-source trace, not independent binary-build equivalence. TIMESTEP exports flow/SST dt and CFL, not the flow under-relaxation factor or a direct LM time step.'},indent=2)+'\n')


def prepare(destination):
    prior=json.loads((SOURCE.parent/'comparison.json').read_text());cfg=options(SOURCE/'case.cfg')
    if cfg.get('MAX_UPDATE_FLOW','0.2')!='0.2':raise ValueError('Unexpected source flow update limit')
    if any(cfg.get(k)!=v for k,v in {'CFL_NUMBER':'2.0','CFL_REDUCTION_TURB':'1.0','CFL_ADAPT':'NO','LOW_MACH_PREC':'YES','LINEAR_SOLVER_ITER':'80','LINEAR_SOLVER_ERROR':'1E-6'}.items()):raise ValueError('Source settings differ')
    if binary_hash(SOURCE/'restart_flow.dat')!=prior['cases']['r1']['endpoint']['restart']['sha256']:raise ValueError('Source endpoint differs')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n/*/flow.vtk\n/*/flow_*.vtk\n')
    archive_source(root/'source_audit.json')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    expected=json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2']
    if binary_hash(mesh)!=expected:raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'source_completed_updates':1730,'cases':CASES,'updates_each':3,
        'threads':1,'timeout_s_each':240,'mesh_sha256':expected,'executable_sha256':EXPECTED_BINARY,
        'source_sha256':{name:binary_hash(SOURCE/name) for name in ['case.cfg','restart_flow.dat','surface_flow.vtk','history.csv','run.json','mesh.su2.gz']},
        'source_audit_sha256':binary_hash(root/'source_audit.json'),
        'hypothesis':'If the default flow update limit controls this trajectory, increasing it may change the next three updates. Also measure local flow/SST pseudo-time distributions.',
        'acceptance':'Same native start, sole paired MAX_UPDATE_FLOW change, identical output policy, zero inner misses and finite/sign endpoints. Null equality is useful bounded evidence; no physical promotion.',
        'limits':'Three updates cannot qualify convergence. Update-limit sensitivity does not directly measure relaxation factors or exclude all limiter/initialization effects. Small local pseudo-time is not proof of the cause of slow convergence.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    for label,limit in CASES.items():(root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),limit))


def campaign(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
    for label,limit in CASES.items():
        if any(binary_hash(SOURCE/name)!=sha for name,sha in spec['source_sha256'].items()):raise ValueError('Protected source changed')
        if (root/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),limit):raise ValueError('Prepared input changed')
        print('Running3 matched updates: '+label,flush=True)
        result=run(EXECUTABLE,root/(label+'_input.cfg'),root/'mesh.su2',root/label,iterations=3,threads=1,timeout_s=240,
                   restart_source=SOURCE/'restart_flow.dat',iteration_offset=1730,history_fields=HISTORY,stop_condition=history_guard)
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz')
        if result['status']!='batch_completed' or result['history_rows']!=3:raise ValueError('Incomplete diagnostic; evidence retained')
        volume=root/label/'flow.vtk';packed=volume.with_suffix('.vtk.gz');packed.write_bytes(gzip.compress(volume.read_bytes(),mtime=0))
        (root/label/'export.json').write_text(json.dumps({'volume_sha256':binary_hash(volume),'compressed_sha256':binary_hash(packed)},indent=2)+'\n')
    return analyze(root)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={};histories={}
    if binary_hash(root/'source_audit.json')!=spec['source_audit_sha256']:raise ValueError('Source audit changed')
    raw=gzip.decompress((root/'limit02/mesh.su2.gz').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=spec['mesh_sha256']:raise ValueError('Mesh changed')
    mesh,cells,markers=read_su2(root/'limit02/mesh.su2')
    for label,limit in CASES.items():
        folder=root/label;export=json.loads((folder/'export.json').read_text());packed=folder/'flow.vtk.gz';volume=folder/'flow.vtk'
        if binary_hash(packed)!=export['compressed_sha256']:raise ValueError('Volume archive changed')
        if not volume.exists():volume.write_bytes(gzip.decompress(packed.read_bytes()))
        if binary_hash(volume)!=export['volume_sha256']:raise ValueError('Volume changed')
        points,fields=read_surface(volume);distance,mapping=cKDTree(mesh).query(points[:,:2])
        if len(points)!=len(mesh) or len(np.unique(mapping))!=len(mesh) or distance.max()>1e-5 or not np.all(np.isfinite(points)) or np.max(abs(points[:,2]))>1e-12:raise ValueError('Invalid volume mapping')
        rows=read_history(folder/'history.csv');histories[label]=rows
        if len(rows)!=3 or not all(v['Min CFL']==2 and v['Max CFL']==2 for v in rows):raise ValueError('Wrong count/flow CFL')
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Initial state differs')
        dt=fields['Delta_Time'];tdt=fields['Turb_Delta_Time'];cfl=fields['CFL'];tcfl=fields['Turb_CFL']
        if np.any(dt<=0) or np.any(tdt<0) or not np.all(cfl==2):raise ValueError('Invalid exported timestep fields')
        masks=regions(points[:,:2]);wall=np.isin(mapping,np.unique(markers['Airfoil']));masks['wall_nodes']=wall
        quantiles=lambda a:np.quantile(a,[0,.01,.5,.99,1]).tolist()
        state=snapshot(folder,2,1730)
        cases[label]={'updates':len(rows),'endpoint':state,'history_screen':assess(rows),
            'linear_target_misses':{key:sum(v[key]>-6 for v in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
            'dt_quantiles':{name:quantiles(dt[mask]) for name,mask in masks.items()},'all_dt_quantiles':quantiles(dt),
            'sst_over_flow_dt_quantiles':quantiles(tdt/dt),'sst_cfl_quantiles':quantiles(tcfl),
            'dt_extrema_relative_difference_from_history':{'min':float(dt.min()/rows[-1]['Min DT']-1),'max':float(dt.max()/rows[-1]['Max DT']-1)},
            'base_equals_numbered':{'restart':binary_hash(folder/'restart_flow.dat')==state['restart']['sha256'],'wall':binary_hash(folder/'surface_flow.vtk')==state['wall_sha256']},
            'qualified_coefficients':None}
    a,b=options(root/'limit02/case.cfg'),options(root/'limit10/case.cfg')
    diff={k:{'limit02':a.get(k),'limit10':b.get(k)} for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    if diff!={'MAX_UPDATE_FLOW':{'limit02':'0.2','limit10':'1.0'}}:raise ValueError('Unexpected paired setting changes')
    before=options(SOURCE/'case.cfg')
    expected={'ITER','OUTPUT_FILES','VOLUME_OUTPUT'}|({'MAX_UPDATE_FLOW'} if before.get('MAX_UPDATE_FLOW')!='0.2' else set())
    if {k for k in before.keys()|a.keys() if before.get(k)!=a.get(k)}!=expected:raise ValueError('Unexpected control changes')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()):raise ValueError('Protected source modified')
    nearwall=first_layer_observations(mesh,cells,markers,root/'limit02/restart_flow.dat')
    report={'cases':cases,'paired_option_difference':diff,'source_preserved':preserved,'first_layer_observations':nearwall,
        'histories_exact':histories['limit02']==histories['limit10'],
        'native_endpoints_exact':binary_hash(root/'limit02/restart_flow.dat')==binary_hash(root/'limit10/restart_flow.dat'),
        'wall_endpoints_exact':binary_hash(root/'limit02/surface_flow.vtk')==binary_hash(root/'limit10/surface_flow.vtk'),
        'force_trace_max_absolute_difference':{key:max(abs(a[key]-b[key]) for a,b in zip(histories['limit02'],histories['limit10'])) for key in ['CL','CD','CMz']},
        'candidate_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['cases','first_layer_observations']},indent=2));return report


if __name__=='__main__':
    import sys
    if sys.argv[1]=='prepare':prepare(sys.argv[2])
    elif sys.argv[1]=='run':campaign(sys.argv[2])
    elif sys.argv[1]=='analyze':analyze(sys.argv[2])
    else:raise ValueError('Expected prepare,run,analyze')
