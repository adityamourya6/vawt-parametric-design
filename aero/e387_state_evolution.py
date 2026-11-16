"""Compare saved measured-section states; no new solve or acceptance policy."""
import json
import gzip
import hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_measured_convergence import inspect_restart
from aero.e387_boundary_mesh import read_su2
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options
from aero.su2_surface_stabilization import wall_comparison

INITIAL=Path('output/e387_measured_convergence/20261115/block01/run')
FINAL=Path('output/e387_cfl_comparison/20261115/matched100/cfl1')
SCALING=Path('output/e387_residual_scaling/20261116/endpoint402')


def load_state(path,count):
    metadata=inspect_restart(path,count)
    data=np.frombuffer(Path(path).read_bytes(),dtype='<f8',count=count*10,offset=350).reshape(count,10)
    if np.any(data[:,2]<=0):raise ValueError('Nonpositive density')
    fields={'Density':data[:,2],'Velocity':data[:,3:5]/data[:,2,None],
            'Total_energy_density':data[:,5],'TKE':data[:,6],'Omega':data[:,7],
            'LM_gamma':data[:,8],'LM_Re_t':data[:,9]}
    return data[:,:2],fields,metadata


def weighted_change(initial,final,weights):
    initial=np.asarray(initial,float);final=np.asarray(final,float);weights=np.asarray(weights,float)
    if initial.shape!=final.shape or len(initial)!=len(weights) or len(initial)==0 or initial.ndim not in [1,2] or weights.ndim!=1 or np.any(weights<=0):
        raise ValueError('Invalid weighted state arrays')
    if not all(np.all(np.isfinite(v)) for v in [initial,final,weights]):raise ValueError('Nonfinite state/weights')
    delta=(final-initial)**2;baseline=initial**2
    if initial.ndim==2:delta=delta.sum(axis=1);baseline=baseline.sum(axis=1)
    total=float(np.sum(weights*delta));denominator=float(np.sum(weights*baseline))
    return {'relative_l2_change':float(np.sqrt(total/denominator)) if denominator>0 else None,
            'absolute_rms_change':float(np.sqrt(total/weights.sum())),
            'initial_mean':np.average(initial,axis=0,weights=weights).tolist(),
            'final_mean':np.average(final,axis=0,weights=weights).tolist()}


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    scale=json.loads((SCALING/'analysis.json').read_text())
    weights=np.load(SCALING/'native_dual_areas.npy',allow_pickle=False)
    if binary_hash(SCALING/'native_dual_areas.npy')!=scale['native_dual_areas_sha256']:raise ValueError('Areas differ')
    mesh,cells,markers=read_su2(INITIAL/'mesh.su2')
    raw=(INITIAL/'mesh.su2').read_bytes() if (INITIAL/'mesh.su2').exists() else gzip.decompress((INITIAL/'mesh.su2.gz').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=scale['mesh_sha256']:raise ValueError('Native mesh identity differs')
    a,initial,ameta=load_state(INITIAL/'restart_flow.dat',len(mesh))
    b,final,bmeta=load_state(FINAL/'restart_flow.dat',len(mesh))
    expected_a=json.loads((INITIAL.parent/'assessment.json').read_text())['restart']['sha256']
    expected_b=json.loads((FINAL.parent/'comparison.json').read_text())['cases']['cfl1']['restart']['sha256']
    if ameta['sha256']!=expected_a or bmeta['sha256']!=expected_b:raise ValueError('Saved checkpoint differs from prior assessment')
    if not np.array_equal(a,b):raise ValueError('Checkpoint coordinate order differs')
    distance,mapping=cKDTree(mesh).query(a)
    if distance.max()>1e-10 or len(np.unique(mapping))!=len(mesh):raise ValueError('Checkpoint/native-mesh mapping differs')
    weights=weights[mapping]
    before,after=options(INITIAL/'case.cfg'),options(FINAL/'case.cfg')
    changes={key:{'initial':before.get(key),'final':after.get(key)} for key in before.keys()|after.keys() if before.get(key)!=after.get(key)}
    if set(changes)-{'ITER','RESTART_SOL','SOLUTION_FILENAME'}:raise ValueError('Unexpected physics/numerics differences')
    run=json.loads((FINAL/'run.json').read_text())
    for folder in [INITIAL,FINAL]:
        metadata=json.loads((folder/'run.json').read_text())
        if binary_hash(folder/'case.cfg')!=metadata['input_sha256']['case.cfg']:raise ValueError('Case identity differs')
    if run['history_rows']!=100 or run['iteration_offset']!=301 or run['restart']['sha256']!=ameta['sha256']:
        raise ValueError('Saved-state lineage differs')
    x,y=a[:,0],a[:,1]
    masks={'near_airfoil':(x>-.2)&(x<1.2)&(abs(y)<.25),'upstream':x<-.2,'downstream':x>1.2}
    masks['other']=~(masks['near_airfoil']|masks['upstream']|masks['downstream'])
    result={'initial_update_count':301,'final_update_count':401,'continuation_updates':100,
            'initial_restart':ameta,'final_restart':bmeta,'mesh_sha256':scale['mesh_sha256'],
            'coordinate_order_identical':True,'maximum_native_coordinate_map_distance':float(distance.max()),
            'config_differences':changes,'region_counts':{k:int(v.sum()) for k,v in masks.items()},
            'region_area_fractions':{k:float(weights[v].sum()/weights.sum()) for k,v in masks.items()},
            'state_changes':{},'wall_changes':wall_comparison(INITIAL/'surface_flow.vtk',FINAL/'surface_flow.vtk'),
            'source_surface_sha256':{'initial':binary_hash(INITIAL/'surface_flow.vtk'),'final':binary_hash(FINAL/'surface_flow.vtk')},
            'source_states_preserved':True,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Observed change between saved steady pseudo-iteration states, not physical transient time or error against truth. Regional nodal areas are assigned, not clipped. No release tolerance adopted.'}
    for key in initial:
        p,q=initial[key],final[key];delta=(q-p)**2
        if delta.ndim==2:delta=delta.sum(axis=1)
        greatest=int(delta.argmax())
        result['state_changes'][key]={'regions':{name:{'point_weighted':weighted_change(p[mask],q[mask],np.ones(mask.sum())),
                                                'area_weighted':weighted_change(p[mask],q[mask],weights[mask])} for name,mask in masks.items()},
                                     'global_max_change':{'xy':a[greatest].tolist(),'absolute':float(np.sqrt(delta[greatest]))}}
    if binary_hash(INITIAL/'restart_flow.dat')!=ameta['sha256'] or binary_hash(FINAL/'restart_flow.dat')!=bmeta['sha256']:
        raise ValueError('Source state modified')
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({key:{name:100*value['area_weighted']['relative_l2_change'] for name,value in field['regions'].items()}
                      for key,field in result['state_changes'].items()},indent=2))
    print('Wall relative changes:',json.dumps({k:100*v['relative_l2_change'] for k,v in result['wall_changes']['fields'].items()}))
    return result


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
