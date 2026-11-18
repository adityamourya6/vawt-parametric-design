"""Read-only reconstruction of the measured local pseudo-time restrictions."""
import gzip
import hashlib
import json
from pathlib import Path
import urllib.request
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2,boundary_loop
from aero.e387_nearwall_audit import boundary_geometry
from aero.e387_residual_scaling import dual_areas
from aero.e387_late_state_regions import regions
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_flow_update_probe/20261118/matched3/limit02')


def archive_source(destination):
    files={
        'Common/src/geometry/CPhysicalGeometry.cpp':('07f35c1fb0813e722dd1802bd692115f3a96198cd2e0da3790559452bb0a429f',[(6788,6793),(6838,6850),(6937,6950)]),
        'Common/src/geometry/dual_grid/CEdge.cpp':('2fc69790c92b0d9250035d4e5975b92fe7c45ec72b1207f171b5b91f481741a4',[(84,88)]),
        'SU2_CFD/include/solvers/CFVMFlowSolverBase.hpp':('496938310d2c746ad0e31222d23fd9478ab98ced6795f76c8c7ff85aa3f2d063',[(466,497),(519,544),(553,570)]),
        'SU2_CFD/src/solvers/CEulerSolver.cpp':('a02047d187aeb4dcd5dffadbce9c21243ace41df79f806e58091b99b3465dc20',[(1033,1061),(1763,1808)]),
        'Common/src/CConfig.cpp':('17cbab1350fe9d5f24cb61e8084d9a21fd7f749b5c1cc6776f148a17bf4ad1bf',[(1328,1330),(1402,1408),(1923,1926),(4311,4318)]),
        'SU2_CFD/src/output/CFlowCompOutput.cpp':('4b8bc323df943d2aab441a561777ac3f8a8e57d994a6c17a91c9d68eb94c7b29',[(315,327),(338,344),(358,362)]),
        'SU2_CFD/src/output/CFlowOutput.cpp':('fc2c8f6915952e543a7f02b42bb757d1006762d896b2a488f6136ab05bd85411',[(1652,1659),(1694,1701)]),
    }
    records=[];cache=Path.home()/'AppData/Local/Temp/vawt_su2_860_audit'
    for relative,(expected,ranges) in files.items():
        url='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+relative;local=cache/Path(relative).name
        raw=local.read_bytes() if local.exists() else urllib.request.urlopen(url,timeout=60).read()
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Tagged source hash differs')
        lines=raw.decode().splitlines();records.append({'url':url,'sha256':expected,'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    Path(destination).write_text(json.dumps({'sources':records,'limits':'Pinned tagged algorithms plus observed runtime agreement, not independent binary-build equivalence or physical validation.'},indent=2)+'\n')


def dual_geometry(points,cells,markers):
    """Convex linear tri/quad median dual; normals oriented low-ID to high-ID."""
    points=np.asarray(points,float);pairs=[];pieces=[]
    for size in [3,4]:
        ids=np.array([c for c in cells if len(c)==size],int)
        if not len(ids):continue
        xy=points[ids];center=xy.mean(axis=1)
        e=np.stack([ids,np.roll(ids,-1,axis=1)],axis=-1).reshape(-1,2)
        e=np.sort(e,axis=1);mid=points[e].mean(axis=1);delta=np.repeat(center,size,axis=0)-mid
        n=np.column_stack([delta[:,1],-delta[:,0]])
        orientation=np.sign(np.sum(n*(points[e[:,1]]-points[e[:,0]]),axis=1))
        if np.any(orientation==0):raise ValueError('Degenerate dual segment')
        pairs.append(e);pieces.append(n*orientation[:,None])
    all_pairs=np.vstack(pairs);all_normals=np.vstack(pieces)
    edges,inverse,counts=np.unique(all_pairs,axis=0,return_inverse=True,return_counts=True)
    if np.any((counts<1)|(counts>2)):raise ValueError('Nonmanifold edge')
    normals=np.zeros((len(edges),2));np.add.at(normals,inverse,all_normals)
    if np.any(np.linalg.norm(normals,axis=1)<=0):raise ValueError('Degenerate dual face')
    boundary={};closure=np.zeros_like(points);scale=np.zeros(len(points))
    np.add.at(closure,edges[:,0],normals);np.add.at(closure,edges[:,1],-normals)
    np.add.at(scale,edges[:,0],np.linalg.norm(normals,axis=1));np.add.at(scale,edges[:,1],np.linalg.norm(normals,axis=1))
    tree=cKDTree(points)
    for name,segments in markers.items():
        if name not in ['Airfoil','Farfield']:raise ValueError('Unsupported boundary marker')
        poly=boundary_loop(points,segments);distance,ids=tree.query(poly)
        if distance.max()>1e-12:raise ValueError('Boundary point mapping differs')
        n,_,_=boundary_geometry(poly)
        if name=='Airfoil':n=-n
        boundary[name]=(ids,n);np.add.at(closure,ids,n);np.add.at(scale,ids,np.linalg.norm(n,axis=1))
    relative=np.linalg.norm(closure,axis=1)/scale
    if not np.all(np.isfinite(relative)) or relative.max()>1e-9:raise ValueError('Dual control-volume normal closure fails')
    area,total=dual_areas(points,cells)
    return edges,normals,boundary,area,{'maximum_relative_normal_closure':float(relative.max()),'total_area':total,'edges':len(edges)}


def spectral_steps(edges,normals,boundary,area,velocity,sound,density,mu,mut,cfl,gamma=1.4,pr_lam=.72,pr_turb=.9):
    n=len(area);adv=np.zeros(n);acoustic=np.zeros(n);visc=np.zeros(n)
    if any(not np.all(np.isfinite(v)) for v in [area,velocity,sound,density,mu,mut,cfl]) or np.any(area<=0) or np.any(density<=0) or np.any(sound<=0) or np.any(mu<=0) or np.any(mut<0):raise ValueError('Invalid spectral input')
    a,b=edges.T;length=np.linalg.norm(normals,axis=1)
    eadv=abs(np.sum(.5*(velocity[a]+velocity[b])*normals,axis=1));ea=.5*(sound[a]+sound[b])*length
    lm=.5*(mu[a]+mu[b]);tm=.5*(mut[a]+mut[b]);rho=.5*(density[a]+density[b])
    ev=((4/3)*(lm+tm)+gamma*(lm/pr_lam+tm/pr_turb))/rho*length**2
    for ids in [a,b]:
        np.add.at(adv,ids,eadv);np.add.at(acoustic,ids,ea);np.add.at(visc,ids,ev)
    for ids,normal in boundary.values():
        length=np.linalg.norm(normal,axis=1)
        np.add.at(adv,ids,abs(np.sum(velocity[ids]*normal,axis=1)))
        np.add.at(acoustic,ids,sound[ids]*length)
        value=((4/3)*(mu[ids]+mut[ids])+gamma*(mu[ids]/pr_lam+mut[ids]/pr_turb))/density[ids]*length**2
        np.add.at(visc,ids,value)
    inv=adv+acoustic
    if np.any(inv<=0) or np.any(visc<=0):raise ValueError('Nonpositive spectral sum')
    return {'convective_dt':cfl*area/inv,'viscous_dt':cfl*.25*area**2/visc,
            'acoustic_fraction':acoustic/inv,'lambda_advective':adv,'lambda_acoustic':acoustic,'lambda_viscous':visc}


def analyze(destination):
    cfg=options(SOURCE/'case.cfg')
    if cfg['REF_DIMENSIONALIZATION']!='FREESTREAM_VEL_EQ_MACH' or set(k for k in ['GRID_MOVEMENT','TIME_DOMAIN'] if cfg.get(k,'NO')!='NO'):raise ValueError('Unsupported reference/moving/time-domain case')
    if cfg.get('FLUID_MODEL','STANDARD_AIR') not in ['STANDARD_AIR','IDEAL_GAS'] or cfg.get('CONDUCTIVITY_MODEL','CONSTANT_PRANDTL')!='CONSTANT_PRANDTL' or cfg.get('TURBULENT_CONDUCTIVITY_MODEL','CONSTANT_PRANDTL_TURB')!='CONSTANT_PRANDTL_TURB':raise ValueError('Unsupported material model')
    previous=json.loads((SOURCE.parent/'experiment.json').read_text());export=json.loads((SOURCE/'export.json').read_text())
    if binary_hash(SOURCE/'case.cfg')!=json.loads((SOURCE/'run.json').read_text())['input_sha256']['case.cfg']:raise ValueError('Original run configuration changed')
    protected={name:binary_hash(SOURCE/name) for name in ['case.cfg','flow.vtk.gz','export.json','history.csv','run.json']}
    raw=gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=previous['mesh_sha256']:raise ValueError('Mesh changed')
    if protected['flow.vtk.gz']!=export['compressed_sha256']:raise ValueError('Volume archive changed')
    volume=SOURCE/'flow.vtk'
    if not volume.exists():volume.write_bytes(gzip.decompress((SOURCE/'flow.vtk.gz').read_bytes()))
    if binary_hash(volume)!=export['volume_sha256']:raise ValueError('Raw volume differs')
    mesh,cells,markers=read_su2(SOURCE/'mesh.su2');points,fields=read_surface(volume)
    distance,mapping=cKDTree(mesh).query(points[:,:2])
    if len(points)!=len(mesh) or len(np.unique(mapping))!=len(mesh) or distance.max()>1e-5:raise ValueError('Volume/mesh mapping differs')
    f={}
    for name,value in fields.items():
        reordered=np.empty_like(value);reordered[mapping]=value;f[name]=reordered
    edges,normals,boundary,area,geometry=dual_geometry(mesh,cells,markers)
    gamma=float(cfg.get('GAMMA_VALUE','1.4'));pr_lam=float(cfg.get('PRANDTL_LAM','.72'));pr_turb=float(cfg.get('PRANDTL_TURB','.9'))
    density=gamma*f['Pressure']/f['Temperature'];sound=np.sqrt(f['Temperature'])
    step=spectral_steps(edges,normals,boundary,area,f['Velocity'][:,:2],sound,density,f['Laminar_Viscosity'],f['Eddy_Viscosity'],f['CFL'],gamma,pr_lam,pr_turb)
    predicted=np.minimum(np.minimum(step['convective_dt'],step['viscous_dt']),float(cfg.get('MAX_DELTA_TIME','1000000')))
    error=abs(predicted/f['Delta_Time']-1);ratio=step['viscous_dt']/step['convective_dt']
    masks=regions(mesh);masks['wall_nodes']=np.isin(np.arange(len(mesh)),np.unique(markers['Airfoil']))
    q=lambda a:np.quantile(a,[0,.01,.5,.99,1]).tolist()
    result={'source':str(SOURCE),'source_sha256':protected,'mesh_sha256':previous['mesh_sha256'],'geometry':geometry,
        'model_constants':{'gamma':gamma,'prandtl_laminar':pr_lam,'prandtl_turbulent':pr_turb,'viscous_step_coefficient':.25},
        'point_count':len(mesh),'primitive_density_vs_updated_solution_max_relative_difference':float(np.max(abs(density/f['Density']-1))),
        'mach_consistency_max_absolute_difference':float(np.max(abs(np.linalg.norm(f['Velocity'][:,:2],axis=1)/sound-f['Mach']))),
        'reconstruction_relative_error_quantiles':q(error),'agreement_tolerance':1e-5,'runtime_reconstruction_passed':bool(error.max()<1e-5),
        'regions':{name:{'nodes':int(mask.sum()),'relative_error_quantiles':q(error[mask]),
            'viscous_over_convective_dt_quantiles':q(ratio[mask]),'acoustic_fraction_quantiles':q(step['acoustic_fraction'][mask]),
            'convective_limited_nodes':int(np.sum(ratio[mask]>1+1e-5)),
            'viscous_limited_nodes':int(np.sum(ratio[mask]<1-1e-5)),
            'near_tie_nodes':int(np.sum(abs(ratio[mask]-1)<=1e-5))} for name,mask in masks.items()},
        'source_preserved':{name:binary_hash(SOURCE/name)==sha for name,sha in protected.items()},
        'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
        'limits':'Calorically perfect gas, constant Prandtl, static 2D tri/quad median dual, serial case. Primitive density reconstructed from cached P/T to avoid assuming updated conservative density has the same stage. ASCII/stage differences are tested against runtime dt. Limiting the pseudo-time formula does not prove the cause of nonlinear convergence failure or imply physical time.'}
    if not all(result['source_preserved'].values()):raise ValueError('Source data changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    archive_source(root/'source_audit.json');result['source_audit_sha256']=binary_hash(root/'source_audit.json')
    np.savez_compressed(root/'spectral_fields.npz',convective_dt=step['convective_dt'],viscous_dt=step['viscous_dt'],runtime_dt=f['Delta_Time'],acoustic_fraction=step['acoustic_fraction'],relative_error=error)
    result['spectral_fields_sha256']=binary_hash(root/'spectral_fields.npz')
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'runtime_reconstruction_passed':result['runtime_reconstruction_passed'],'relative_error_quantiles':q(error),'regions':result['regions']},indent=2))
    return result


if __name__=='__main__':
    import sys
    analyze(sys.argv[1])
