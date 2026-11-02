from analyze_iges_baseline import *
from scipy.optimize import least_squares, minimize
from scipy.spatial import cKDTree

def main():
    g=IGES(OUT/'rotor_exact.igs');checks=[];envelope=[]
    for sid,fid in [(63,99),(101,137),(751,787),(789,825),(887,923),(925,961)]:
        grid,meta=g.nurbs_surface(sid,n=41);bounds=meta['bounds']
        uv=np.array([(a,b) for a in np.linspace(*bounds[:2],41) for b in np.linspace(*bounds[2:],41)])
        tree=cKDTree(grid.reshape(-1,3))
        errs=[]
        p=np.concatenate([g.curve(q,31) for q in g.boundary_curves(fid)])
        for target in p[::max(1,len(p)//12)]:
            _,idx=tree.query(target);x=uv[idx]
            def fun(t):return g.nurbs_surface(sid,u=[t[0]],vv=[t[1]])[0][0,0]-target
            opt=least_squares(fun,np.maximum(np.minimum(x,[bounds[1]-1e-12,bounds[3]-1e-12]),[bounds[0]+1e-12,bounds[2]+1e-12]),bounds=([bounds[0],bounds[2]],[bounds[1],bounds[3]]),gtol=1e-12,xtol=1e-12,ftol=1e-12,max_nfev=150)
            errs.append(float(np.linalg.norm(opt.fun)))
        checks.append({'surface_id':sid,'boundary_points_checked':len(errs),'max_boundary_to_surface_error_mm':max(errs)})
        def radiusneg(t):
            p=g.nurbs_surface(sid,u=[t[0]],vv=[t[1]])[0][0,0]
            return -float(np.hypot(p[0],p[2]))
        flat=grid.reshape(-1,3);rad=np.linalg.norm(flat[:,[0,2]],axis=1)
        best=[]
        for idx in np.argsort(rad)[-4:]:
            opt=minimize(radiusneg,uv[idx],method='Nelder-Mead',bounds=[bounds[:2],bounds[2:]],options={'xatol':1e-11,'fatol':1e-10})
            best.append((-opt.fun,opt.x.tolist()))
        radius,uvmax=max(best,key=lambda q:q[0]);envelope.append({'surface_id':sid,'max_radius_mm':radius,'at_uv':uvmax})
    symmetry=[]
    for sid,other,angle in [(63,751,120),(101,789,120),(63,887,-120),(101,925,-120)]:
        p,_=g.nurbs_surface(sid,n=23);q,_=g.nurbs_surface(other,n=23)
        a=math.radians(angle);r=np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])
        error=np.linalg.norm(p@r.T-q,axis=2).max()
        symmetry.append({'reference_surface':sid,'copy_surface':other,'rotation_in_XZ_deg':angle,'max_point_error_mm':float(error)})
    maxerr=max(x['max_boundary_to_surface_error_mm'] for x in checks)
    result={'boundary_surface_consistency':checks,'max_error_mm':maxerr,'blade_copy_symmetry':symmetry,'checks_pass':maxerr<0.001 and max(x['max_point_error_mm'] for x in symmetry)<1e-5,'envelope_optimization':envelope,'rotating_envelope_radius_mm':max(x['max_radius_mm'] for x in envelope),'note':'Numerical consistency checks against independent IGES boundary curves; not an independent physical measurement or proof of kernel-equivalence.'}
    (OUT/'extraction_validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    if not result['checks_pass']:raise RuntimeError('Export consistency or blade symmetry check failed; inspect report before use')
if __name__=='__main__':main()
