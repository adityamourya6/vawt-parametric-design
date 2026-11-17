"""Read-only wall/reference/first-layer audit; no new solve or physical release."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2,boundary_loop
from aero.e387_state_evolution import load_state
from aero.e387_scalar_step_comparison import force_components
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_scalar_step_comparison/20261116/recovered100/r1')
SOURCE_URL='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/SU2_CFD/include/solvers/CFVMFlowSolverBase.inl'
SOURCE_HASH='ef228099073057584c196405b674ff8dbf246a3fa325e636e36eff2a423c4e68'


def archive_source(destination):
    """Archive bounded excerpts only after checking the complete tagged source hash."""
    import urllib.request
    cache=Path.home()/'AppData/Local/Temp/vawt_su2_860_audit/CFVMFlowSolverBase.inl'
    raw=cache.read_bytes() if cache.exists() else urllib.request.urlopen(SOURCE_URL,timeout=60).read()
    if hashlib.sha256(raw).hexdigest()!=SOURCE_HASH:raise ValueError('Tagged force source differs')
    lines=raw.decode('utf-8').splitlines()
    ranges=[(2165,2176),(2233,2242),(2260,2277),(2455,2480),(2575,2613),(2625,2640),(2704,2732)]
    report={'url':SOURCE_URL,'sha256':SOURCE_HASH,
            'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges],
            'scope':'Tagged source path, not independent binary-build equivalence.'}
    Path(destination).write_text(json.dumps(report,indent=2)+'\n')


def boundary_geometry(poly):
    poly=np.asarray(poly,float)
    area=.5*np.sum(poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1))
    if not np.isfinite(area) or abs(area)<1e-15:raise ValueError('Degenerate boundary')
    tangent=.5*(np.roll(poly,-1,axis=0)-np.roll(poly,1,axis=0))
    normal=np.sign(area)*np.column_stack([tangent[:,1],-tangent[:,0]])
    weights=np.linalg.norm(normal,axis=1)
    if np.any(weights<=0):raise ValueError('Degenerate dual boundary normal')
    return normal,weights,tangent/weights[:,None]


def coefficients(poly,contributions,alpha,origin,ref_length):
    force=contributions.sum(axis=0);arm=poly-np.asarray(origin)
    return {'CD':float(force[0]*np.cos(alpha)+force[1]*np.sin(alpha)),
            'CL':float(-force[0]*np.sin(alpha)+force[1]*np.cos(alpha)),
            'CMz':float(np.sum(arm[:,0]*contributions[:,1]-arm[:,1]*contributions[:,0])/ref_length),
            'CFx':float(force[0]),'CFy':float(force[1])}


def first_layer_neighbors(cells,edges):
    keys={tuple(sorted(map(int,e))):0 for e in edges};wall=set(map(int,np.unique(edges)));neighbors={i:set() for i in wall}
    for cell in cells:
        n=len(cell)
        for j,a in enumerate(cell):
            b=cell[(j+1)%n];key=tuple(sorted((a,b)))
            if key not in keys:continue
            keys[key]+=1
            pairs=[(a,cell[(j-1)%n]),(b,cell[(j+2)%n])] if n==4 else [(a,cell[(j+2)%n]),(b,cell[(j+2)%n])]
            for node,off in pairs:
                if off not in wall:neighbors[node].add(off)
    if any(v!=1 for v in keys.values()):raise ValueError('Wall edge does not have exactly one fluid-cell parent')
    return neighbors


def audit(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    archive_source(root/'source_audit.json')
    protected={name:binary_hash(SOURCE/name) for name in ['case.cfg','restart_flow.dat','surface_flow.vtk','forces_breakdown.dat','run.json','history.csv','mesh.su2.gz']}
    batch=json.loads((SOURCE/'run.json').read_text());prior=json.loads((SOURCE.parent/'comparison.json').read_text())['cases']['r1']
    if protected['restart_flow.dat']!=prior['endpoint']['restart']['sha256']:raise ValueError('Checkpoint differs')
    raw=(SOURCE/'mesh.su2').read_bytes() if (SOURCE/'mesh.su2').exists() else gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=batch['input_sha256']['mesh.su2']:raise ValueError('Mesh differs')
    mesh,cells,markers=read_su2(SOURCE/'mesh.su2');poly=boundary_loop(mesh,markers['Airfoil']);tree=cKDTree(mesh)
    distance,wall_ids=tree.query(poly)
    if distance.max()>1e-12 or len(np.unique(wall_ids))!=len(poly):raise ValueError('Wall/mesh mapping differs')
    coords,fields,metadata=load_state(SOURCE/'restart_flow.dat',len(mesh));distance,mapping=tree.query(coords)
    if distance.max()>1e-10 or len(np.unique(mapping))!=len(mesh):raise ValueError('Native/mesh mapping differs')
    velocity=np.empty_like(fields['Velocity']);velocity[mapping]=fields['Velocity']
    surface,wall_fields=read_surface(SOURCE/'surface_flow.vtk');d,wall_mapping=cKDTree(surface[:,:2]).query(poly)
    if d.max()>1e-6 or len(np.unique(wall_mapping))!=len(poly):raise ValueError('Wall export/mesh mapping differs')
    wall={key:value[wall_mapping] for key,value in wall_fields.items()}
    cfg=options(SOURCE/'case.cfg');text=(SOURCE/'forces_breakdown.dat').read_text()
    def value(label):
        m=re.search(re.escape(label)+r'\s*([-+0-9.eE]+)',text)
        if not m:raise ValueError('Missing reference '+label)
        return float(m.group(1))
    rho=value('Free-stream density (non-dim):');mu=value('Free-stream viscosity (non-dim):')
    if cfg['REF_DIMENSIONALIZATION']!='FREESTREAM_VEL_EQ_MACH':raise ValueError('Unsupported reference convention')
    speed=float(cfg['MACH_NUMBER']);qinf=.5*rho*speed**2;ref_area=float(cfg['REF_AREA']);ref_length=float(cfg['REF_LENGTH'])
    re_length=float(cfg['REYNOLDS_LENGTH']);alpha=np.deg2rad(float(cfg['AOA']));wind=np.array([np.cos(alpha),np.sin(alpha)])
    reynolds=rho*speed*re_length/mu;recorded_ref_force=read_history(SOURCE/'history.csv')[-1]['RefForce']
    normal,weights,tangent=boundary_geometry(poly);origin=[float(cfg['REF_ORIGIN_MOMENT_X']),float(cfg['REF_ORIGIN_MOMENT_Y'])]
    pressure=coefficients(poly,-wall['Pressure_Coefficient'][:,None]*normal/ref_area,alpha,origin,ref_length)
    tangent_force=coefficients(poly,wall['Skin_Friction_Coefficient'][:,:2]*weights[:,None]/ref_area,alpha,origin,ref_length)
    printed=force_components(SOURCE/'forces_breakdown.dat')
    pressure_errors={key:pressure[key]-printed[key]['pressure'] for key in ['CL','CD','CMz']}
    friction_remainder={key:printed[key]['friction']-tangent_force[key] for key in ['CL','CD','CMz']}
    temperature=wall['Temperature'];sutherland=110.4/float(cfg['FREESTREAM_TEMPERATURE'])
    expected_mu=mu*temperature**1.5*(1+sutherland)/(temperature+sutherland)
    mu_error=float(np.max(abs(expected_mu/wall['Laminar_Viscosity']-1)))
    neighbors=first_layer_neighbors(cells,markers['Airfoil']);samples=[];chord=float(np.ptp(poly[:,0]));leading=float(poly[:,0].min())
    for fraction in [.1,.25,.5,.75,.9]:
        target=leading+fraction*chord;group=np.flatnonzero(abs(poly[:,0]-target)<.01*chord)
        split=.5*(poly[group,1].min()+poly[group,1].max())
        for side,mask in [('upper',poly[group,1]>split),('lower',poly[group,1]<split)]:
            choices=group[mask];i=int(choices[np.argmin(abs(poly[choices,0]-target))]);node=int(wall_ids[i]);n=normal[i]/weights[i];t=tangent[i].copy()
            if np.dot(t,wind)<0:t=-t
            off=[j for j in neighbors[node] if np.dot(mesh[j]-poly[i],n)>0]
            if not off:raise ValueError('No first-layer fluid neighbor at station')
            other=min(off,key=lambda j:np.linalg.norm(mesh[j]-poly[i]));offset=mesh[other]-poly[i];height=float(np.dot(offset,n))
            u=float(np.dot(velocity[other]-velocity[node],t));cf_fd=float(wall['Laminar_Viscosity'][i]*u/(height*qinf))
            cf=float(np.dot(wall['Skin_Friction_Coefficient'][i,:2],t))
            samples.append({'target_x_fraction':fraction,'side':side,'wall_node':node,'off_wall_node':int(other),
                            'wall_xy':poly[i].tolist(),'off_wall_xy':mesh[other].tolist(),'normal_height':height,
                            'neighbor_distance':float(np.linalg.norm(offset)),'off_wall_tangent_velocity_over_freestream':u/speed,
                            'off_wall_normal_velocity_over_freestream':float(np.dot(velocity[other],n)/speed),
                            'one_sided_cf_estimate':cf_fd,'exported_tangent_cf':cf,'wall_y_plus':float(wall['Y_Plus'][i])})
    report={'source':str(SOURCE),'source_sha256':protected,'mesh_sha256':batch['input_sha256']['mesh.su2'],'native_restart':metadata,
            'wall_nodes':len(poly),'wall_to_export_max_distance':float(d.max()),'native_to_mesh_max_distance':float(distance.max()),
            'native_wall_max_speed':float(np.linalg.norm(velocity[wall_ids],axis=1).max()),
            'exported_wall_max_speed':float(np.linalg.norm(wall['Velocity'],axis=1).max()),
            'reference':{'rho_infinity_nd':rho,'speed_infinity_nd':speed,'viscosity_infinity_nd':mu,'q_infinity_nd':qinf,
                         'reynolds_from_nd_values':reynolds,'configured_reynolds':float(cfg['REYNOLDS_NUMBER']),
                         'mesh_x_extent':chord,'reference_area':ref_area,'reference_length':ref_length,'history_force_reference':recorded_ref_force,
                         'sutherland_wall_mu_max_relative_difference':mu_error},
            'pressure_reintegration':pressure,'printed_force_components':printed,'pressure_minus_printed':pressure_errors,
            'tangent_only_viscous_reintegration':tangent_force,'printed_full_viscous_minus_tangent_only':friction_remainder,
            'station_samples':samples,'source_preserved':{name:binary_hash(SOURCE/name)==sha for name,sha in protected.items()},
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'One saved unconverged state. Point samples are mesh-edge first-layer diagnostics, not complete boundary-layer profiles or thickness estimates. One-sided gradients do not reproduce the solver WLS gradient/storage stage. Tangential Cf omits normal viscous traction used by full force integration. No physical error, cause or convergence promotion.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    if not all(report['source_preserved'].values()):raise ValueError('Protected source changed')
    print(json.dumps({key:report[key] for key in ['native_wall_max_speed','reference','pressure_minus_printed','printed_full_viscous_minus_tangent_only','station_samples']},indent=2))


if __name__=='__main__':
    import sys
    audit(sys.argv[1])
