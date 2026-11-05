"""Recover native profile anchors and generate dependent three-section placement.

Produces placed profile curves and verification, not a blade solid or native loft.
"""
from pathlib import Path
import json
import sys
import hashlib
import numpy as np
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree
from reproduce_blade import Blade

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output/profile_placement'
SOURCES=ROOT/'reports/helical_baseline/source_sketches'
sys.path.insert(0,str(ROOT/'tools'))
from compare_source_sketch_profiles import read_entities, values, points

BASELINE={'height_mm':410.,'guide_radius_mm':127.5,'total_twist_deg':123.,
          'top_global_angle_deg':75.,'profile_rotation_offset_deg':0.}


def twist_angle_deg(s, settings):
    """Fixed upper phase; positive Phi is the verified bottom-minus-top angle."""
    s = np.asarray(s)
    a = settings.get('twist_distribution', 0.)
    return settings['top_global_angle_deg']+settings['total_twist_deg']*(1-s-a*s*(1-s))


def twist_rate_deg(s, settings):
    return -settings['total_twist_deg']*(1+settings.get('twist_distribution', 0.)*(1-2*np.asarray(s)))


def frame(s,settings):
    for key,value in settings.items():
        if not np.isfinite(value):raise ValueError(f'Non-finite {key}')
    if settings['height_mm']<=0 or settings['guide_radius_mm']<=0 or not 0<=s<=1:
        raise ValueError('Positive height/radius and section fraction in [0,1] required')
    angle=np.radians(twist_angle_deg(s,settings))
    radial=np.array([np.cos(angle),0.,np.sin(angle)])
    tangent=np.array([-np.sin(angle),0.,np.cos(angle)])
    anchor=settings['guide_radius_mm']*radial+np.array([0.,s*settings['height_mm'],0.])
    return anchor,radial,tangent


def place(local,s,settings):
    anchor,radial,tangent=frame(s,settings)
    beta=np.radians(settings['profile_rotation_offset_deg'])
    rotation=np.array([[np.cos(beta),np.sin(beta)],[-np.sin(beta),np.cos(beta)]])
    q=np.asarray(local)@rotation
    return anchor+q[:,0,None]*radial+q[:,1,None]*tangent


def curve(segment,n=501):
    if segment['type']=='arc':
        angle=np.radians(np.linspace(segment['start_angle_deg'],segment['start_angle_deg']+segment['signed_sweep_deg'],n))
        return np.array(segment['centre_mm'])+segment['radius_mm']*np.column_stack([np.cos(angle),np.sin(angle)])
    cp=np.array(segment['control_points_mm']);w=np.array(segment['weights']);k=segment['degree'];knots=segment['knots']
    t=np.linspace(knots[k],knots[-k-1],n)
    p=BSpline(knots,np.column_stack([cp*w[:,None],w]),k)(t)
    return p[:,:2]/p[:,2,None]


def extract_profiles():
    native=json.loads((SOURCES/'native_construction_details.json').read_text())['splines']
    result=[];checks=[]
    for name,s in [('Sketch9',0.),('Sketch7',.5),('Sketch4',1.)]:
        path=SOURCES/f'{name}.dxf'
        entities=[e for e in read_entities(path) if e['type'] in ['ARC','SPLINE']]
        arcs=[e for e in entities if e['type']=='ARC']
        aa,bb=[points(e,2) for e in arcs]
        d=np.linalg.norm(aa[:,None]-bb[None],axis=2);i,j=np.unravel_index(d.argmin(),d.shape)
        a2=(aa[i]+bb[j])/2
        observed=np.array([a2[0],410*s,-a2[1]])
        expected,radial,tangent=frame(s,BASELINE)
        basis=np.array([radial[[0,2]],tangent[[0,2]]]).T
        # DXF plane coordinates map to rotor X,Z as (x,-y).
        def local(p):
            p=np.asarray(p).copy();p[:,1]*=-1
            return (p-observed[[0,2]])@basis
        segments=[];roundtrip=[]
        for e in entities:
            original=points(e,501);target=np.column_stack([original[:,0],np.full(len(original),410*s),-original[:,1]])
            if e['type']=='ARC':
                centre=local([[values(e,10)[0],values(e,20)[0]]])[0]
                ends=local(points(e,2));offset=ends[0]-centre
                seg={'type':'arc','radius_mm':values(e,40)[0],'centre_mm':centre.tolist(),
                     'start_angle_deg':float(np.degrees(np.arctan2(offset[1],offset[0]))),
                     'signed_sweep_deg':-((values(e,51)[0]-values(e,50)[0])%360)}
            else:
                source=native[name]
                original=BSpline(source['knots'],np.array(source['control_points_mm']),source['degree'])(np.linspace(0,1,501))[:,:2]
                target=np.column_stack([original[:,0],np.full(len(original),410*s),-original[:,1]])
                cp=local(np.array(source['control_points_mm'])[:,:2])
                seg={'type':'bspline','degree':source['degree'],'knots':source['knots'],
                     'weights':[1.]*len(cp),'control_points_mm':cp.tolist(),'source':'Native SolidWorks ICurve B-spline coefficients'}
            segments.append(seg)
            roundtrip.append(float(np.linalg.norm(place(curve(seg),s,BASELINE)-target,axis=1).max()))
        anchor_error=float(np.linalg.norm(expected-observed))
        result.append({'name':name,'height_fraction':s,'local_axes':['radial','azimuthal tangent'],
                       'anchor':'Shared sharp endpoint of R100 and R170 arcs','segments':segments})
        checks.append({'profile':name,'height_mm':410*s,'global_angle_deg':75+123*(1-s),
                       'source_anchor_mm':observed.tolist(),'guide_anchor_error_mm':anchor_error,
                       'profile_transform_roundtrip_max_error_mm':max(roundtrip)})
    return result,checks


def contour(profile,n=201):
    segments=profile['segments']
    large=next(curve(e,n) for e in segments if e['type']=='arc' and abs(e['radius_mm']-170)<1e-8)
    small=next(curve(e,n) for e in segments if e['type']=='arc' and abs(e['radius_mm']-100)<1e-8)
    joining=next(curve(e,n) for e in segments if e['type']=='bspline')
    if np.linalg.norm(large[-1])<np.linalg.norm(large[0]):large=large[::-1]
    if np.linalg.norm(small[-1])<np.linalg.norm(small[0]):small=small[::-1]
    if np.linalg.norm(joining[-1]-large[-1])<np.linalg.norm(joining[0]-large[-1]):joining=joining[::-1]
    return np.concatenate([large,joining,small[::-1]])


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    profiles,checks=extract_profiles()
    model={'units':'mm','baseline':BASELINE,
           'guide_equation':'theta(s)=theta_top+twist*(1-s); G(s)=(R*cos(theta),H*s,R*sin(theta))',
           'profile_equation':'P=G+q_r*e_r+q_t*e_t, after optional rotation of local q about its anchor',
           'frame':'Horizontal planes normal to shaft Y; positive theta=atan2(Z,X)',
           'profiles':profiles,
           'source_native_detail_sha256':hashlib.sha256((SOURCES/'native_construction_details.json').read_bytes()).hexdigest(),
           'source_dxf_sha256':{p['name']:hashlib.sha256((SOURCES/(p['name']+'.dxf')).read_bytes()).hexdigest() for p in profiles}}
    (OUT/'profiles_local.json').write_text(json.dumps(model,indent=2))
    variants={name:dict(BASELINE,total_twist_deg=twist) for name,twist in [('baseline_123deg',123.),('example_90deg',90.),('example_150deg',150.)]}
    variant_checks=[];placed={}
    for name,settings in variants.items():
        placed[name]={'settings':settings,'derived_pitch_mm':360*settings['height_mm']/settings['total_twist_deg'],'profiles':[]}
        for p in profiles:
            local=contour(p);world=place(local,p['height_fraction'],settings)
            expected=frame(p['height_fraction'],settings)[0]
            # Anchor is an explicit local origin; placement must preserve shape distances.
            err=float(np.linalg.norm(place([[0.,0.]],p['height_fraction'],settings)[0]-expected))
            distance_error=float(np.abs(np.linalg.norm(world-world[0],axis=1)-np.linalg.norm(local-local[0],axis=1)).max())
            variant_checks.append({'variant':name,'profile':p['name'],'anchor_error_mm':err,'rigid_shape_distance_error_mm':distance_error})
            placed[name]['profiles'].append({'name':p['name'],'height_fraction':p['height_fraction'],'points_mm':world.tolist()})
    # Additional height, radius, and local pitch rotation examples, without changing the original files.
    for settings in [dict(BASELINE,height_mm=500),dict(BASELINE,guide_radius_mm=150),dict(BASELINE,profile_rotation_offset_deg=12)]:
        for p in profiles:
            q=contour(p);world=place(q,p['height_fraction'],settings)
            assert np.max(np.abs(world[:,1]-p['height_fraction']*settings['height_mm']))<1e-10
            assert abs(np.linalg.norm(frame(p['height_fraction'],settings)[0][[0,2]])-settings['guide_radius_mm'])<1e-10
            assert np.max(abs(np.linalg.norm(world-world[0],axis=1)-np.linalg.norm(q-q[0],axis=1)))<1e-9
    # Quantify approximation of the native sharp-edge B-spline to the ideal helix.
    blade=Blade(ROOT/'output/mathematical_blade/blade_equations.json')
    seam=blade.grid(101,[0.],np.linspace(0,1,1001))[0]
    ideal=np.array([frame(float(np.clip(p[1]/410,0,1)),BASELINE)[0] for p in seam])
    seam_error=np.linalg.norm(seam-ideal,axis=1)
    contour_screen=[]
    for p in profiles:
        source_points=np.concatenate([place(curve(segment),p['height_fraction'],BASELINE) for segment in p['segments']])
        native=np.concatenate([blade.grid(sid,np.linspace(*blade.data['surfaces'][str(sid)]['parameter_bounds'][:2],10001),[1-p['height_fraction']])[:,0] for sid in [101,63]])
        distances=cKDTree(native).query(source_points)[0]
        contour_screen.append({'profile':p['name'],'source_points_checked':len(source_points),
                               'max_source_point_to_sampled_native_section_mm':float(distances.max()),
                               'rms_source_point_to_sampled_native_section_mm':float(np.sqrt(np.mean(distances**2)))})
    results={'baseline_profile_checks':checks,'variant_checks':variant_checks,
             'native_sharp_edge_to_ideal_helix_max_sample_error_mm':float(seam_error.max()),
             'source_profiles_to_finished_loft_section_screen':contour_screen,
             'source_contour_warning':'Arcs use DXF analytic definitions; joining splines use verified native coefficients. Nearest sampled section distances include sampling and loft approximation effects. This is profile placement, not a new solid loft.',
             'guide_radius_correction':{'old_incorrect_radius_mm':125.,'verified_radius_mm':127.5,'verified_diameter_mm':255.,
                                        'evidence':'Native Helix/Spiral1 Edit Feature callout Dia 255 mm; all three DXF sharp endpoints have radius 127.5 mm.'},
             'dimension_98_status':'All three native 98 mm dimensions attach to the sharp guide corner and the middle fit point of the joining spline. Point-to-point distances verified; this is not a complete profile definition.',
             'scope':'Three analytic source profiles and dependent placement rules; no loft or blade solid generated.',
             'checks_pass':max(r['guide_anchor_error_mm'] for r in checks)<1e-7 and max(r['profile_transform_roundtrip_max_error_mm'] for r in checks)<1e-7 and max(r['rigid_shape_distance_error_mm'] for r in variant_checks)<1e-9}
    (OUT/'placed_profiles.json').write_text(json.dumps(placed,indent=2))
    (OUT/'validation.json').write_text(json.dumps(results,indent=2))
    plot(profiles,variants)
    assert results['checks_pass']
    print(json.dumps(results,indent=2))


def plot(profiles,variants):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig=plt.figure(figsize=(15,6))
    for i,(name,settings) in enumerate(variants.items()):
        ax=fig.add_subplot(1,3,i+1,projection='3d')
        guide=np.array([frame(s,settings)[0] for s in np.linspace(0,1,201)])
        ax.plot(guide[:,0],guide[:,2],guide[:,1],color='#66717e',linestyle='--',label='Helix through sharp corners')
        for p,color in zip(profiles,['#297caa','#34876c','#bb653e']):
            q=place(contour(p),p['height_fraction'],settings)
            ax.plot(q[:,0],q[:,2],q[:,1],color=color,label=p['name'])
            a=frame(p['height_fraction'],settings)[0];ax.scatter(a[0],a[2],a[1],color=color,s=25)
        ax.set(xlabel='X (mm)',ylabel='Z (mm)',zlabel='Y / height (mm)',title=f"Twist {settings['total_twist_deg']:g} degrees")
        ax.set_xlim(-160,160);ax.set_ylim(-160,160);ax.set_zlim(0,410)
        ax.set_box_aspect((280,280,410));ax.view_init(22,-60)
        if i==0:ax.legend(fontsize=7,loc='upper left')
    fig.suptitle('Dependent profile placement — baseline and illustrative twist changes (curves only)')
    fig.tight_layout();fig.savefig(OUT/'placement_examples.png',dpi=150);plt.close(fig)


if __name__=='__main__':main()
