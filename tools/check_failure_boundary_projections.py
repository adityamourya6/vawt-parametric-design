"""Independently refine worst native boundary distances on exported NURBS."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from analyze_iges_baseline import IGES
from compare_native_loft import equations
from compare_twist_identity import Surface
from profile_placement import curve,place
from verify_helical_candidate import artifact_sha256


def project(points,path):
    iges=IGES(path)
    ids=sorted({int(e['values'][1]) for e in iges.e.values() if e['type']==144})
    ids=[sid for sid in ids if np.ptp(iges.nurbs_surface(sid,n=3)[0][...,1])>1e-7]
    specs=equations(iges,ids)['surfaces']
    surfaces=[]
    uv=np.array([(u,v) for u in np.linspace(0,1,17) for v in np.linspace(0,1,17)])
    for sid,spec in specs.items():
        surface=Surface(spec)
        values=np.array([surface.value_jac(q)[0] for q in uv])
        surfaces.append((sid,surface,cKDTree(values)))
    rows=[]
    for point in points:
        best=None
        for sid,surface,tree in surfaces:
            _,indices=tree.query(point,k=2)
            for index in np.atleast_1d(indices):
                result=least_squares(lambda q:surface.value_jac(q)[0]-point,np.clip(uv[index],1e-12,1-1e-12),
                    jac=lambda q:surface.value_jac(q)[1],bounds=([0.,0.],[1.,1.]),ftol=1e-13,xtol=1e-13,gtol=1e-13,max_nfev=150)
                error=float(np.linalg.norm(result.fun))
                if result.success and (best is None or error<best['distance_mm']):
                    best={'point_mm':point.tolist(),'surface':sid,'normalized_uv':result.x.tolist(),'distance_mm':error}
        if best is None:
            raise RuntimeError('No converged projection')
        rows.append(best)
    return rows


def main():
    reports=[]
    for case in ['doe1105c03','doe1105c04']:
        folder=ROOT/'output/helical_failure_audit/20261105/joined2'/case
        samples=np.loadtxt(folder/'boundary_samples.csv',delimiter=',')
        selected=[]
        for group in range(4):
            rows=samples[samples[:,0]==group]
            selected.extend(rows[np.argsort(rows[:,-1])[-3:]])
        selected=np.array(selected)
        result=project(selected[:,3:6],folder/'joined_diagnostic.igs')
        report={'case':case,'native_query_distances_mm':selected[:,-1].tolist(),'refined_projections':result,
                'max_refined_distance_mm':max(r['distance_mm'] for r in result),
                'iges_sha256':artifact_sha256(folder/'joined_diagnostic.igs'),
                'scope':'Local bounded NURBS projections on exported side-patch parameter domains; not a global Hausdorff bound or independent trim-domain certification.'}
        reports.append(report)
        print(case,report['max_refined_distance_mm'],flush=True)
    case='doe1105c01'
    folder=ROOT/'output/native_loft_reconstruction'/case
    data=json.loads((folder/'inputs.json').read_text())
    points=np.concatenate([place(curve(segment,11),profile['height_fraction'],data['settings']) for profile in data['profiles'] for segment in profile['segments']])
    guide=np.loadtxt(folder/'guide_samples.csv',delimiter=',',skiprows=1)[::50,1:4]
    points=np.concatenate([points,guide])
    projections=project(points,folder/'reconstructed_blade.igs')
    reports.append({'case':case,'kind':'accepted_original_positive_control','profile_samples':99,'guide_samples':len(guide),
                    'max_profile_distance_mm':max(r['distance_mm'] for r in projections[:99]),
                    'max_guide_distance_mm':max(r['distance_mm'] for r in projections[99:]),'projections':projections})
    print(case,'control',reports[-1]['max_profile_distance_mm'],reports[-1]['max_guide_distance_mm'],flush=True)
    target=ROOT/'output/helical_failure_audit/20261105/boundary_projection_crosscheck.json'
    if target.exists():
        raise FileExistsError(target)
    target.write_text(json.dumps(reports,indent=2))


if __name__=='__main__':
    main()
