"""Check size versus shape variation using actual surface-plane intersections."""
from analyze_iges_baseline import *
from scipy.optimize import brentq
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

G=IGES(OUT/'rotor_exact.igs')
SPLIT=.499565477388317
def surface(sid,u,v):return G.nurbs_surface(sid,u=[u],vv=[v])[0][0,0]
def midpoint(v):return (surface(101,0,v)+surface(101,SPLIT,v))/2
def section(s,normal_span=False,n=501):
    v0=brentq(lambda v:midpoint(v)[1]-410*s,0,1) if 0<s<1 else 1-s
    origin=midpoint(v0)
    dv=1e-5;va=max(0,v0-dv);vb=min(1,v0+dv)
    normal=(midpoint(vb)-midpoint(va)) if normal_span else np.array([0.,1.,0.])
    normal=normal/np.linalg.norm(normal)
    ps=[];missing=0
    for sid,us in [(101,np.linspace(0,SPLIT,n)),(63,np.linspace(SPLIT,1,n)[1:])]:
        for u in us:
            if normal_span:
                def f(v):return (surface(sid,u,v)-origin)@normal
                if f(0)*f(1)>0:missing+=1;continue
                v=brentq(f,0,1,xtol=2e-13)
            else:v=v0
            ps.append(surface(sid,u,v))
    if missing:raise ValueError(f'Section s={s} incomplete: {missing} missing roots')
    p=np.array(ps)
    # Closed outline starts at the sharp patch seam. Use farthest outline point as nose proxy.
    te=(p[0]+p[-1])/2
    le=p[np.argmax(np.linalg.norm(p-te,axis=1))]
    chord=np.linalg.norm(le-te);e=(le-te)/chord
    n2=np.cross(normal,e);n2/=np.linalg.norm(n2)
    q=(p-te)@np.stack([e,n2],axis=1)
    if np.mean(q[:,1])<0:q[:,1]*=-1
    return p,q,chord,float(np.abs((p-origin)@normal).max())
def resample(q,n=1001):
    q=np.vstack([q,q[0]])
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    keep=np.r_[True,np.diff(lengths)>1e-10];lengths=lengths[keep];q=q[keep]
    t=np.linspace(0,lengths[-1],n,endpoint=False)
    return np.column_stack([np.interp(t,lengths,q[:,j]) for j in range(2)])
def thickness(q,chord):
    # Vertical intersections of a closed polygon; measures upper-lower gap at same x.
    a=q[:-1];b=q[1:];ts=[]
    for x in np.linspace(.001*chord,.999*chord,999):
        mask=((a[:,0]<=x)&(b[:,0]>x))|((b[:,0]<=x)&(a[:,0]>x))
        aa=a[mask];bb=b[mask]
        y=aa[:,1]+(x-aa[:,0])*(bb[:,1]-aa[:,1])/(bb[:,0]-aa[:,0])
        if len(y)>=2:ts.append(float(y.max()-y.min()))
    return max(ts)
def compare(reference,q):
    a=resample(reference);b=resample(q)
    a-=a.mean(0);b-=b.mean(0)
    # Scale candidate to reference and rotate; this removes size and orientation.
    u,_,vt=np.linalg.svd(b.T@a);r=u@vt
    if np.linalg.det(r)<0:u[:,-1]*=-1;r=u@vt
    scale=np.sum((b@r)*a)/np.sum(b*b);fit=scale*b@r
    da=cKDTree(a).query(fit)[0];db=cKDTree(fit).query(a)[0]
    return {'similarity_scale_to_reference':float(scale),'symmetric_nearest_rms_reference_mm':float(np.sqrt((np.mean(da**2)+np.mean(db**2))/2)),'symmetric_max_reference_mm':float(max(da.max(),db.max()))}
def main():
    rows=[];fig,axs=plt.subplots(1,2,figsize=(13,5))
    for mode,stations,ax in [(False,[0,.25,.5,.75,1],axs[0]),(True,[.25,.5,.75],axs[1])]:
        _,ref,_,_=section(.5,mode)
        for s in stations:
            p,q,c,err=section(s,mode)
            t=thickness(q,c)
            row={'section_plane':'normal_to_midpoint_span' if mode else 'normal_to_shaft','s':s,'nominal_height_mm':410*s,'geometric_chord_mm':c,'maximum_polygon_thickness_mm':t,'thickness_chord_ratio':t/c,'closure_gap_mm':float(np.linalg.norm(p[0]-p[-1])),'max_plane_residual_mm':err,**compare(ref,q)}
            rows.append(row);ax.plot(q[:,0]/c,q[:,1]/c,label=f's={s:.2f}')
        ax.set_aspect('equal');ax.grid(alpha=.25);ax.legend();ax.set(xlabel='Chord-normalized x',ylabel='Chord-normalized y',title='Normal to midpoint span' if mode else 'Normal to shaft')
    fig.suptitle('CAD section verification: scale and orientation removed')
    fig.tight_layout();fig.savefig(OUT/'verified_normalized_section_comparison.png',dpi=170)
    result={'method':'Intersect exact exported blade surfaces with planes; normalize by geometric TE-to-farthest-point chord. Compare equal-arc-length boundaries after similarity fit. Local plane normal follows chord-join-midpoint curve, not an independently identified pitch axis.','rows':rows,'max_plane_residual_mm':max(r['max_plane_residual_mm'] for r in rows),'max_closure_gap_mm':max(r['closure_gap_mm'] for r in rows)}
    (OUT/'verified_section_shape_variation.json').write_text(json.dumps(result,indent=2))
    with (OUT/'verified_section_shape_variation.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(result,indent=2))
    assert result['max_plane_residual_mm']<1e-6
    assert result['max_closure_gap_mm']<1e-5
if __name__=='__main__':main()
