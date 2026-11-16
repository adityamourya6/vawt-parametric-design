"""Median-dual area reconstruction and alternative residual diagnostics."""
import gzip
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2
from aero.su2_backend import binary_hash
from aero.su2_wall_probe import read_surface
from aero.e387_hybrid_residuals import RESIDUALS

SOURCE = Path('output/e387_hybrid_residuals/20261115/endpoint401')


def dual_areas(points, cells):
    """2D nonperiodic median dual: vertex/edge-midpoint/mean-cell triangles."""
    points = np.asarray(points, float); areas = np.zeros(len(points)); cell_total = 0.
    if any(len(cell) not in [3,4] for cell in cells): raise ValueError('Only tri/quad cells supported')
    for size in [3,4]:
        ids = np.array([cell for cell in cells if len(cell)==size],int)
        if not len(ids): continue
        q = points[ids]; center = q.mean(axis=1)[:,None,:]
        previous = .5*(q+np.roll(q,1,axis=1)); following = .5*(q+np.roll(q,-1,axis=1))
        a = previous-q; b = center-q; c = following-q
        patch = .5*(abs(a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0])+
                    abs(c[:,:,0]*b[:,:,1]-c[:,:,1]*b[:,:,0]))
        polygon = .5*abs(np.sum(q[:,:,0]*np.roll(q[:,:,1],-1,axis=1)-q[:,:,1]*np.roll(q[:,:,0],-1,axis=1),axis=1))
        if not np.allclose(patch.sum(axis=1),polygon,rtol=1e-9,atol=1e-18) or np.any(patch<=0):
            raise ValueError('Invalid median-dual partition')
        np.add.at(areas,ids.ravel(),patch.ravel()); cell_total += float(polygon.sum())
    if not np.all(np.isfinite(areas)) or np.any(areas<=0):
        raise ValueError('Nonpositive or missing nodal areas')
    if abs(areas.sum()/cell_total-1)>1e-12:
        raise ValueError('Dual/primal area sums differ')
    return areas, cell_total


def norms(residual, area, masks):
    residual = np.asarray(residual,float); area = np.asarray(area,float)
    if residual.shape!=area.shape or residual.ndim!=1 or not np.all(np.isfinite(residual)) or np.any(area<=0) or not np.all(np.isfinite(area)):
        raise ValueError('Invalid residual/area arrays')
    definitions = {'raw_point': residual**2, 'per_area_point': (residual/area)**2,
                   'per_area_area_weighted': residual**2/area}
    result = {}
    for name, energy in definitions.items():
        total = float(energy.sum())
        if not np.isfinite(total) or total<=0: raise ValueError('Invalid residual energy')
        denominator = float(area.sum()) if name=='per_area_area_weighted' else len(residual)
        result[name] = {'rms':float(np.sqrt(total/denominator)),
                        'regions':{key:float(energy[mask].sum()/total) for key,mask in masks.items()}}
    return result


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True,exist_ok=False)
    export = json.loads((SOURCE/'exports.json').read_text()); probe=SOURCE/'probe'
    packed = probe/'flow.vtk.gz'
    if binary_hash(packed)!=export['compressed_volume_sha256']: raise ValueError('Volume archive differs')
    volume = probe/'flow.vtk'
    if not volume.exists(): volume.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(volume)!=export['volume_sha256']: raise ValueError('Volume differs')
    points,fields=read_surface(volume); mesh,cells,markers=read_su2(probe/'mesh.su2')
    spec=json.loads((SOURCE/'experiment.json').read_text())
    # read_su2 supports the compressed mesh when the raw rebuildable copy is absent.
    mesh_raw=(probe/'mesh.su2').read_bytes() if (probe/'mesh.su2').exists() else gzip.decompress((probe/'mesh.su2.gz').read_bytes())
    import hashlib
    if hashlib.sha256(mesh_raw).hexdigest()!=spec['mesh_sha256']: raise ValueError('Mesh identity differs')
    distance,mapping=cKDTree(mesh).query(points[:,:2])
    if len(mapping)!=len(mesh) or len(np.unique(mapping))!=len(mesh) or distance.max()>1e-5:
        raise ValueError('Mesh/volume point mapping differs')
    native,total=dual_areas(mesh,cells); area=native[mapping]
    np.save(root/'native_dual_areas.npy',native,allow_pickle=False)
    x,y=points[:,0],points[:,1]
    masks={'near_airfoil':(x>-.2)&(x<1.2)&(abs(y)<.25),
           'upstream':x<-.2,'downstream':x>1.2}
    masks['other']=~(masks['near_airfoil']|masks['upstream']|masks['downstream'])
    result={'source':str(SOURCE),'source_volume_sha256':export['volume_sha256'],'mesh_sha256':spec['mesh_sha256'],
            'native_dual_areas_sha256':binary_hash(root/'native_dual_areas.npy'),
            'area_definition':'Sum absolute vertex/edge-midpoint/mean-cell-center triangle areas; 2D, nonperiodic, per unit span',
            'nodal_area_quantiles':np.quantile(native,[0,.01,.5,.99,1]).tolist(),
            'dual_area_sum':float(native.sum()),'primal_area_sum':total,
            'nodal_area_regions':{key:float(area[mask].sum()/area.sum()) for key,mask in masks.items()},
            'region_point_counts':{key:int(mask.sum()) for key,mask in masks.items()},
            'definitions':{'raw_point':'sqrt(sum(R^2)/N), original raw history norm',
                           'per_area_point':'sqrt(sum((R/A)^2)/N), fine-point-weighted diagnostic',
                           'per_area_area_weighted':'sqrt(sum(R^2/A)/sum(A)), area-weighted R/A diagnostic'},
            'residuals':{},'aerodynamic_validated':False,'actual_design_eligible':False,
            'acceptance':'Existing raw history and force screens unchanged; alternative norms have no adopted release thresholds',
            'limits':'Source-algorithm reconstruction, not direct runtime per-node volume export. Region areas assigned by node masks, not clipped geometrically. No new CFD run.'}
    for key,_ in RESIDUALS:
        value=fields[key]; summary=norms(value,area,masks)
        for name,array in [('raw',abs(value)),('per_area',abs(value/area))]:
            i=int(array.argmax())
            summary[name+'_maximum']={'xy':points[i,:2].tolist(),'mesh_node':int(mapping[i]),
                                      'absolute_value':float(array[i]),'dual_area':float(area[i])}
        result['residuals'][key]=summary
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({key:{name:data[name]['regions'] for name in ['raw_point','per_area_point','per_area_area_weighted']}
                      for key,data in result['residuals'].items()},indent=2))
    return result


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
