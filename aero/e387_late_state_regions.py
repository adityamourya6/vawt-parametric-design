"""Read-only localization of state evolution, not residual error or physical time."""
import json
import gzip
import hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2
from aero.e387_state_evolution import load_state,weighted_change
from aero.su2_backend import binary_hash

WEIGHTS=Path('output/e387_residual_scaling/20261116/endpoint402')


def regions(points):
    x,y=np.asarray(points).T
    masks={'near_airfoil':(x>-.2)&(x<1.2)&(abs(y)<.25),'upstream':x<-.2,'downstream':x>1.2}
    masks['other']=~(masks['near_airfoil']|masks['upstream']|masks['downstream'])
    if not np.all(np.sum(list(masks.values()),axis=0)==1):raise ValueError('Regions do not partition nodes')
    if any(not v.any() for v in masks.values()):raise ValueError('Empty diagnostic region')
    return masks


def analyze(source,destination):
    source=Path(source);root=Path(destination)
    comparison=json.loads((source/'comparison.json').read_text());spec=json.loads((source/'experiment.json').read_text())
    if not all(c['full_budget_completed'] and not c['snapshot_errors'] for c in comparison['cases'].values()):raise ValueError('Complete verified states required')
    scale=json.loads((WEIGHTS/'analysis.json').read_text());weights_path=WEIGHTS/'native_dual_areas.npy'
    if binary_hash(weights_path)!=scale['native_dual_areas_sha256'] or spec['mesh_sha256']!=scale['mesh_sha256']:raise ValueError('Area/mesh provenance differs')
    weights_mesh=np.load(weights_path,allow_pickle=False)
    mesh_file=source/'cfl2/mesh.su2'
    raw=mesh_file.read_bytes() if mesh_file.exists() else gzip.decompress(mesh_file.with_suffix('.su2.gz').read_bytes())
    if hashlib.sha256(raw).hexdigest()!=spec['mesh_sha256']:raise ValueError('Archived mesh identity differs')
    mesh,_,_=read_su2(mesh_file);root.mkdir(parents=True,exist_ok=False)
    protected={};result={}
    for label,case in comparison['cases'].items():
        folder=source/label;left,right=case['snapshots'][-2:]
        a,initial,ameta=load_state(folder/left['restart_file'],len(mesh))
        b,final,bmeta=load_state(folder/right['restart_file'],len(mesh))
        if ameta['sha256']!=left['restart']['sha256'] or bmeta['sha256']!=right['restart']['sha256']:raise ValueError('Native identity differs')
        if not np.array_equal(a,b):raise ValueError('Native coordinates differ')
        distance,mapping=cKDTree(mesh).query(a)
        if distance.max()>1e-10 or len(np.unique(mapping))!=len(mesh):raise ValueError('Native/mesh mapping differs')
        weights=weights_mesh[mapping];masks=regions(a);fields={}
        for key,p in initial.items():
            q=final[key];delta=(q-p)**2
            if delta.ndim==2:delta=delta.sum(axis=1)
            energy=weights*delta;total=float(energy.sum());largest=int(delta.argmax())
            fields[key]={'global_area_weighted':weighted_change(p,q,weights),
                'regions':{name:{'area_weighted':weighted_change(p[mask],q[mask],weights[mask]),
                                 'point_weighted':weighted_change(p[mask],q[mask],np.ones(mask.sum())),
                                 'share_of_area_weighted_squared_change':float(energy[mask].sum()/total) if total>0 else None}
                           for name,mask in masks.items()},
                'maximum_nodal_change':{'xy':a[largest].tolist(),'absolute':float(np.sqrt(delta[largest]))}}
        protected[label]={left['restart_file']:ameta['sha256'],right['restart_file']:bmeta['sha256']}
        result[label]={'branch_update_endpoints':[left['completed_branch_updates'],right['completed_branch_updates']],
            'lineage_endpoints':[left['completed_lineage_updates'],right['completed_lineage_updates']],
            'native_to_mesh_max_distance':float(distance.max()),'region_counts':{n:int(m.sum()) for n,m in masks.items()},
            'region_area_fractions':{n:float(weights[m].sum()/weights.sum()) for n,m in masks.items()},'fields':fields}
    preserved=all(binary_hash(source/label/name)==sha for label,files in protected.items() for name,sha in files.items())
    if not preserved:raise ValueError('Source states changed')
    report={'source_comparison':str(source),'source_comparison_sha256':binary_hash(source/'comparison.json'),
            'mesh_sha256':spec['mesh_sha256'],'weights_sha256':binary_hash(weights_path),
            'source_states_sha256':protected,'source_preserved':preserved,'cases':result,
            'region_definitions':{'near_airfoil':'-0.2 < x < 1.2 and abs(y) < 0.25','upstream':'x < -0.2','downstream':'x > 1.2','other':'complement; regions partition all nodes'},
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Saved-state changes over 100 pseudo-iterations, not algebraic residuals, physical transient time, error versus truth or a root cause. Nodal dual areas are assigned to regions, not geometrically clipped. Region metrics have no adopted release threshold.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    import sys
    analyze(sys.argv[1],sys.argv[2])
