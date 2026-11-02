"""Measure exported blade surfaces; retain geometric definitions, not airfoil claims."""
from analyze_iges_baseline import *
from scipy.optimize import minimize, brentq
from scipy.spatial.distance import pdist, squareform
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    g=IGES(OUT/'rotor_exact.igs')
    pairs=[(63,101),(751,789),(887,925)]
    rows=[];profiles={};summary=[]
    for bi,(upper,lower) in enumerate(pairs,1):
        _,meta=g.nurbs_surface(upper,n=3);split=meta['bounds'][0]
        us1=np.linspace(0,split,601);us2=np.linspace(split,1,601)
        pbase=np.concatenate([g.nurbs_surface(lower,u=us1,vv=[1])[0][:,0],g.nurbs_surface(upper,u=us2,vv=[1])[0][1:,0]])[:,[0,2]]
        for s in np.linspace(0,1,101):
            # v runs from y=410 at v=0 to y=0 at v=1; solve to target height.
            target=410*s
            vf=brentq(lambda v:float(g.nurbs_surface(lower,u=[0],vv=[v])[0][0,0,1]-target),0,1,xtol=1e-12) if 0<s<1 else 1-s
            p1=g.nurbs_surface(lower,u=us1,vv=[vf])[0][:,0]
            p2=g.nurbs_surface(upper,u=us2,vv=[vf])[0][:,0]
            p=np.concatenate([p1,p2[1:]])
            # Endpoints of the two spline patches are a reproducible chord proxy.
            a=p1[0,[0,2]];b=p1[-1,[0,2]]
            chord=b-a;c=np.linalg.norm(chord);e=chord/c;n=np.array([-e[1],e[0]])
            q=p[:,[0,2]];loc=(q-a)@np.stack([e,n],axis=1)
            mid=(a+b)/2;r=np.linalg.norm(mid)
            ang=np.degrees(np.arctan2(mid[1],mid[0]));ori=np.degrees(np.arctan2(e[1],e[0]))
            radial=mid/r;tang=np.array([-radial[1],radial[0]])
            pitch=np.degrees(np.arctan2(e@radial,e@tang))
            pitch=(pitch+90)%180-90
            # Rotation-only comparison with root profile, using source-parameter correspondence.
            aa=pbase-pbase.mean(0);bb=q-q.mean(0);u,_,vt=np.linalg.svd(aa.T@bb);rot=u@vt
            if np.linalg.det(rot)<0:u[:,-1]*=-1;rot=u@vt
            residual=np.linalg.norm(aa@rot-bb,axis=1)
            row={'blade':bi,'s':float(s),'height_mm':target,'surface_v':vf,'section_y_spread_mm':np.ptp(p[:,1]),'join_chord_mm':c,'normal_extent_mm':np.ptp(loc[:,1]),'midpoint_radius_mm':r,'midpoint_azimuth_deg':ang,'chord_orientation_deg':ori,'pitch_proxy_deg':pitch,'root_rigid_fit_rms_mm':np.sqrt(np.mean(residual**2)),'root_rigid_fit_max_mm':residual.max(),'radial_max_mm':np.linalg.norm(q,axis=1).max()}
            rows.append(row)
            if round(s*100)%10==0:profiles[f'blade_{bi}_s_{s:.2f}']={'points_mm':p.tolist(),'local_join_frame_mm':loc.tolist()}
        rr=[r for r in rows if r['blade']==bi]
        az=np.degrees(np.unwrap(np.radians([r['midpoint_azimuth_deg'] for r in rr])))
        for r,a in zip(rr,az):r['midpoint_azimuth_unwrapped_deg']=a
        summary.append({'blade':bi,'span_mm':410,'midpoint_angular_sweep_deg':az[-1]-az[0],'join_chord_min_mm':min(r['join_chord_mm'] for r in rr),'join_chord_max_mm':max(r['join_chord_mm'] for r in rr),'normal_extent_min_mm':min(r['normal_extent_mm'] for r in rr),'normal_extent_max_mm':max(r['normal_extent_mm'] for r in rr),'max_root_rigid_fit_error_mm':max(r['root_rigid_fit_max_mm'] for r in rr),'max_section_y_spread_mm':max(r['section_y_spread_mm'] for r in rr),'sampled_max_radius_mm':max(r['radial_max_mm'] for r in rr)})
    with (OUT/'blade_sections_101_stations.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
    (OUT/'blade_profile_coordinates.json').write_text(json.dumps(profiles))
    (OUT/'blade_section_summary.json').write_text(json.dumps(summary,indent=2))
    fig,axs=plt.subplots(2,2,figsize=(11,8))
    r=[r for r in rows if r['blade']==1];s=[x['s'] for x in r]
    for ax,key,label in zip(axs.ravel(),['join_chord_mm','midpoint_radius_mm','midpoint_azimuth_unwrapped_deg','pitch_proxy_deg'],['Join-to-join chord (mm)','Chord-midpoint radius (mm)','Chord-midpoint azimuth (deg)','Pitch proxy (deg)']):
        ax.plot(s,[x[key] for x in r]);ax.set(xlabel='Normalized blade height',ylabel=label);ax.grid(alpha=.25)
    fig.suptitle('Native CAD blade measurements — geometric chord convention')
    fig.tight_layout();fig.savefig(OUT/'blade_span_measurements.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,5))
    for s in [0,.25,.5,.75,1]:
        # Direct evaluations, same parameter convention.
        vf=brentq(lambda v:float(g.nurbs_surface(101,u=[0],vv=[v])[0][0,0,1]-410*s),0,1) if 0<s<1 else 1-s
        p=np.concatenate([g.nurbs_surface(101,u=np.linspace(0,.499565477388317,1201),vv=[vf])[0][:,0],g.nurbs_surface(63,u=np.linspace(.499565477388317,1,1201),vv=[vf])[0][1:,0]])[:,[0,2]]
        a=p[0];b=p[1200];e=(b-a)/np.linalg.norm(b-a);n=np.array([-e[1],e[0]])
        q=(p-a)@np.stack([e,n],1);ax.plot(q[:,0],q[:,1],label=f's={s:.2f}')
    ax.set_aspect('equal');ax.set(xlabel='Along join chord (mm)',ylabel='Normal to join chord (mm)',title='Horizontal CAD sections in each section’s chord frame')
    ax.legend();ax.grid(alpha=.25);fig.tight_layout();fig.savefig(OUT/'blade_section_profiles.png',dpi=160)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
