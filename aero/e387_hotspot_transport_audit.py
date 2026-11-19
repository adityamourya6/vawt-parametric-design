"""Read-only endpoint field/transport audit; no term decomposition or physical release."""
import hashlib
import json
from pathlib import Path
import urllib.request
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2
from aero.e387_cfl200_residuals import protected
from aero.e387_state_evolution import load_state
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_cfl200_residuals/20261119/end602')
SOURCES={
    'SU2_CFD/src/solvers/CTransLMSolver.cpp':
        ('b825ea691051515f4c8e779ca201e568f094a0feca823e9c7455f67b16ccbbd8',[(103,130),(278,288),(298,367),(454,475)]),
    'SU2_CFD/include/solvers/CScalarSolver.inl':
        ('828fb7f64ef58a14d0a0d21011787d082de2d3827a1bba06c753ec367079fb58',[(117,150),(525,557)]),
    'Common/src/CConfig.cpp':
        ('17cbab1350fe9d5f24cb61e8084d9a21fd7f749b5c1cc6776f148a17bf4ad1bf',[(9266,9270)]),
    'SU2_CFD/include/numerics/scalar/scalar_edge_flux.hpp':
        ('028264b073e431948569d690a06cf89ae7086ea1a304ccd316d6f71c8cce33ab',[(351,378),(467,484)]),
}


def edges_from_cells(cells):
    edges=[]
    for size in (3,4):
        ids=np.array([c for c in cells if len(c)==size],dtype=int)
        if len(ids):edges.append(np.stack([ids,np.roll(ids,-1,axis=1)],axis=-1).reshape(-1,2))
    return np.unique(np.sort(np.vstack(edges),axis=1),axis=0)


def edge_jump(values,edges):
    """Dimensionless endpoint contrast, not a gradient or accuracy indicator."""
    q=np.asarray(values,float)
    a,b=edges.T
    return abs(q[a]-q[b])/np.maximum(np.maximum(abs(q[a]),abs(q[b])),1e-12)


def source_trace():
    cache=Path.home()/'AppData/Local/Temp/vawt_su2_860_audit';records=[]
    for relative,(sha,ranges) in SOURCES.items():
        url='https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+relative
        local=cache/Path(relative).name
        raw=local.read_bytes() if local.exists() else urllib.request.urlopen(url,timeout=30).read()
        if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('Tagged source hash differs: '+relative)
        records.append({'url':url,'sha256':sha,'line_ranges':ranges})
    return records


def analyze(destination):
    source=json.loads((SOURCE/'analysis.json').read_text())
    spec=json.loads((SOURCE/'experiment.json').read_text())
    receipt=json.loads((SOURCE/'exports.json').read_text())
    if not source['localization_verified']:raise ValueError('Verified localization required')
    before={n:binary_hash(SOURCE/n) for n in ['analysis.json','experiment.json','exports.json','residual_fields.npz',
        'probe/flow.vtk.gz','probe/restart_input.dat','probe/case.cfg','probe/history.csv','probe/mesh.su2.gz']}
    if before['probe/flow.vtk.gz']!=receipt['compressed_volume_sha256']:raise ValueError('Volume archive changed')
    if binary_hash(SOURCE/'probe/flow.vtk')!=receipt['volume_sha256']:raise ValueError('Raw export differs')
    if before['probe/restart_input.dat']!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Native input changed')
    if before['residual_fields.npz']!=source['diagnostic_arrays_sha256']:raise ValueError('Diagnostic fields changed')
    original_protected=protected(SOURCE)
    mesh,cells,markers=read_su2(SOURCE/'probe/mesh.su2')
    if binary_hash(SOURCE/'probe/mesh.su2')!=spec['mesh_sha256']:raise ValueError('Mesh differs')
    points,f=read_surface(SOURCE/'probe/flow.vtk')
    distance,mapping=cKDTree(mesh).query(points[:,:2])
    if len(np.unique(mapping))!=len(mesh) or len(points)!=len(mesh) or distance.max()>1e-5:raise ValueError('Incomplete export mapping')
    native_xy,native,_=load_state(SOURCE/'probe/restart_input.dat',len(mesh))
    if np.max(abs(native_xy-mesh))>1e-12:raise ValueError('Native input ordering differs from mesh')
    # Put every exported quantity into native mesh order before adjacency comparisons.
    fields={}
    for name,value in f.items():
        a=np.empty_like(value);a[mapping]=value;fields[name]=a
    edges=edges_from_cells(cells);a,b=edges.T
    qnames=['Density','LM_gamma','LM_Re_t','Omega']
    change={name:{'maximum_absolute_change':float(np.max(abs(fields[name]-native[name]))),
                   'relative_l2_change':float(np.linalg.norm(fields[name]-native[name])/np.linalg.norm(native[name]))}
            for name in qnames}
    jumps={name:edge_jump(fields[name],edges) for name in ['LM_gamma','LM_Re_t']}
    mask=(mesh[:,0]>.95)&(mesh[:,0]<1.05)&(abs(mesh[:,1])<.05)
    # Conservative-state velocity is separate from the potentially cached primitive output.
    velocity=fields['Momentum'][:,:2]/fields['Density'][:,None]
    velocity_discrepancy=np.linalg.norm(fields['Velocity'][:,:2]-velocity,axis=1)
    top={}
    for residual,detail in source['residuals'].items():
        records=[]
        for old in detail['top_raw_points']:
            i=old['mesh_node'];incident=(a==i)|(b==i)
            neighbors=np.unique(edges[incident]);neighbors=neighbors[neighbors!=i]
            records.append({'mesh_node':i,'xy':mesh[i].tolist(),'stored_residual':float(fields[residual][i]),
                'output_values':{name:float(fields[name][i]) for name in qnames+['Delta_Time','Turb_Delta_Time','Pressure']},
                'input_values':{name:float(native[name][i]) for name in qnames},
                'output_conservative_velocity':velocity[i].tolist(),
                'neighbors':len(neighbors),'is_farfield_node':bool(i in markers['Farfield']),
                'neighbor_ranges':{name:[float(fields[name][neighbors].min()),float(fields[name][neighbors].max())] for name in ['LM_gamma','LM_Re_t']},
                'maximum_incident_endpoint_contrast':{name:float(value[incident].max()) for name,value in jumps.items()}})
        top[residual]=records
    cfg=options(SOURCE/'probe/case.cfg');intensity=float(cfg['FREESTREAM_TURBULENCEINTENSITY'])*100
    if not .027<=intensity<=1.3:raise ValueError('This audit pins the active low-intensity correlation branch')
    re_inf=1173.51-589.428*intensity+.2196/intensity**2
    far=np.unique(markers['Farfield']);gamma=fields['LM_gamma'];re=fields['LM_Re_t']
    report={'source':str(SOURCE),'input_sha256':before,'tagged_sources':source_trace(),
        'active_scalar_options':{k:cfg[k] for k in ['MUSCL_TURB','SLOPE_LIMITER_TURB','CONV_NUM_METHOD_TURB','CFL_NUMBER','CFL_REDUCTION_TURB']},
        'one_extra_update_changes':change,'post_update_ranges':{name:[float(fields[name].min()),float(fields[name].max())] for name in qnames},
        'implementation_bounds':{'gamma':[1e-4,5.0],'transition_re':[1e-4,1e15],
            'gamma_at_lower_bound_nodes':int(np.sum(np.isclose(gamma,1e-4,rtol=0,atol=1e-12))),
            'gamma_above_one_nodes':int(np.sum(gamma>1)),
            'output_nodes_outside_code_bounds':int(np.sum((gamma<1e-4-1e-12)|(gamma>5)|(re<1e-4)|(re>1e15)))},
        'farfield':{'nodes':len(far),'prescribed_ghost_gamma':1.,'prescribed_ghost_re_theta':re_inf,
            'output_gamma_range':[float(gamma[far].min()),float(gamma[far].max())],
            'output_re_theta_range':[float(re[far].min()),float(re[far].max())],
            'limits':'Ghost prescription is not a strong boundary-node Dirichlet equality, especially at outflow.'},
        'trailing_edge_box':{'nodes':int(mask.sum()),'negative_conservative_ux_nodes':int(np.sum(velocity[mask,0]<0)),
            'conservative_ux_range':[float(velocity[mask,0].min()),float(velocity[mask,0].max())]},
        'primitive_vs_conservative_velocity':{'maximum_absolute_difference':float(velocity_discrepancy.max()),
            'limits':'Output/update staging plus ASCII rounding; not a physical discrepancy or same-stage residual decomposition.'},
        'hotspot_node_neighborhoods':top,'original_protected':original_protected,
        'source_preserved':{n:binary_hash(SOURCE/n)==sha for n,sha in before.items()},
        'root_cause_established':False,'residual_terms_separated':False,'qualified_coefficients':None,
        'aerodynamic_validated':False,'actual_design_eligible':False,
        'limits':'Read-only observations from one unconverged output and its input. Neighbor contrasts are not reconstructed face overshoots. Stored net residual is not split into convection, diffusion or sources. Tagged code does not independently prove binary-build equivalence.'}
    if not all(report['source_preserved'].values()):raise ValueError('Source changed during audit')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['one_extra_update_changes','implementation_bounds','farfield','trailing_edge_box','primitive_vs_conservative_velocity']},indent=2))
    return report


if __name__=='__main__':
    import sys
    analyze(sys.argv[1])
