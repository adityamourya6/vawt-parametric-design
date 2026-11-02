from analyze_iges_baseline import *
from scipy.spatial import cKDTree
import hashlib

def main():
    combined={}
    for stem in ['rotor','base']:
        g=IGES(OUT/f'{stem}_exact.igs')
        (OUT/f'{stem}_iges_entities.json').write_text(json.dumps({'units':'mm','global':g.global_text,'entities':g.e},indent=2))
        faces=[];revolutions=[];allpoints=[]
        for eid,e in g.e.items():
            if e['type']==128 and stem=='rotor':
                surface,_=g.nurbs_surface(eid,n=81)
                if np.ptp(surface[:,:,1])>200:
                    allpoints.append(surface.reshape(-1,3))
            if e['type']==144:
                pp=[g.curve(q,601) for q in g.boundary_curves(eid)]
                p=np.concatenate(pp)
                allpoints.append(p)
                faces.append({'face_id':eid,'base_surface':int(e['values'][1]),'min_mm':p.min(0).tolist(),'max_mm':p.max(0).tolist()})
            if e['type']==120:
                axis=g.curve(int(e['values'][1]),2);profile=g.curve(int(e['values'][2]),2)
                d=axis[1]-axis[0];d=d/np.linalg.norm(d)
                off=profile-axis[0];rad=np.linalg.norm(off-(off@d)[:,None]*d,axis=1)
                revolutions.append({'surface_id':eid,'axis_points_mm':axis.tolist(),'generator_points_mm':profile.tolist(),'radius_at_generator_endpoints_mm':rad.tolist(),'angle_range_rad':e['values'][3:5]})
                allpoints.append(g.revolution(eid,121).reshape(-1,3))
        p=np.concatenate(allpoints)
        combined[stem]={'units':'mm','sampled_bounds_mm':[p.min(0).tolist(),p.max(0).tolist()],'sampled_dimensions_mm':np.ptp(p,axis=0).tolist(),'sampled_max_radius_about_Y_mm':np.linalg.norm(p[:,[0,2]],axis=1).max(),'faces':faces,'revolution_surfaces':revolutions}
        print(stem,json.dumps({k:v for k,v in combined[stem].items() if k not in ['faces','revolution_surfaces']}))
        print('Revolution radii and axial ranges:')
        for r in revolutions:
            print(r['surface_id'],np.round(r['radius_at_generator_endpoints_mm'],6),np.round(np.array(r['generator_points_mm'])[:,1],6))
    (OUT/'component_dimensions.json').write_text(json.dumps(combined,indent=2))
    hashes={str(p.relative_to(ROOT)):{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns} for p in (ROOT/'output'/'verified_assembly').glob('*.SLD*') if not p.name.startswith('~$')}
    (OUT/'source_cad_fingerprints.json').write_text(json.dumps(hashes,indent=2))
if __name__=='__main__':main()
