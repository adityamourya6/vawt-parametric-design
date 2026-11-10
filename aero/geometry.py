"""SI horizontal-strip geometry extracted from the verified direct-G1 equations."""
import hashlib
import json
import numpy as np
from helical_design import derived,validate_design
from helical_sections import align_profiles
from helical_smooth_sections import SmoothSections
from helical_thickness import deform_profiles,chord_frame,farthest_spline_point
from profile_placement import extract_profiles,curve,frame

VERSION='horizontal_strip_geometry_v1'

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def section_shape(profile,points_per_side=100,dense_points=2001):
    if type(points_per_side) is not int or points_per_side<30:raise ValueError('At least 30 intervals per side required')
    source=align_profiles([profile])[0]
    segments=source['segments']
    parts=[curve(segments[i],dense_points) for i in [0,2,1]]
    parts[-1]=parts[-1][::-1]
    contour=np.concatenate([parts[0],parts[1][1:],parts[2][1:]])
    contour[[0,-1]]=0.
    le=np.array(chord_frame(source)['nose_mm']);chord=float(np.linalg.norm(le))
    direction=-le/chord;normal=np.array([direction[1],-direction[0]])
    nearest=int(np.argmin(np.linalg.norm(contour-le,axis=1)))
    if nearest in [0,len(contour)-1]:raise ValueError('Leading edge overlaps trailing edge')
    contour=np.insert(contour,nearest,le,axis=0);le_index=nearest
    xy=(contour-le)@np.column_stack([direction,normal])/chord
    area=.5*float(np.sum(xy[:-1,0]*xy[1:,1]-xy[1:,0]*xy[:-1,1]))
    if area<0:xy=xy[::-1];le_index=len(xy)-1-le_index
    def resample(a):
        length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
        keep=np.r_[True,np.diff(length)>1e-14];a=a[keep];length=length[keep]
        target=length[-1]*.5*(1-np.cos(np.linspace(0,np.pi,points_per_side+1)))
        return np.column_stack([np.interp(target,length,a[:,i]) for i in [0,1]])
    upper=resample(xy[:le_index+1]);lower=resample(xy[le_index:])
    upper[0]=[1.,0.];upper[-1]=[0.,0.];lower[0]=[0.,0.];lower[-1]=[1.,0.]
    panel=np.concatenate([upper,lower[1:]])
    quality=validate_shape(panel)
    overhang=max(float(np.max(np.diff(upper[:,0]))),float(np.max(-np.diff(lower[:,0]))))
    canonical=np.round(panel,9);canonical[np.abs(canonical)<.5e-9]=0.
    shape_hash=digest({'normalization':'sharp_TE_farthest_LE_strip_span_plus_Y_v1','coordinates':canonical.tolist()})
    return {'shape_id':shape_hash,'coordinates':panel.tolist(),'chord_m':chord/1000.,'leading_edge_local_mm':le.tolist(),'chord_direction_local':direction.tolist(),'normal_direction_local':normal.tolist(),'leading_edge_definition':'Farthest boundary point from the preserved sharp trailing-edge anchor; geometric convention, aerodynamic suitability pending','sampling':'Cosine-spaced arc length separately on TE-to-LE and LE-to-TE sides; source curves densely sampled','leading_edge_index':points_per_side,'quality':quality,'max_chordwise_overhang':max(0.,overhang),'aerodynamic_polar_validated':False}

def validate_shape(points):
    p=np.asarray(points,dtype=float)
    if p.ndim!=2 or p.shape[1]!=2 or len(p)<7 or not np.all(np.isfinite(p)):raise ValueError('Finite 2D contour required')
    if np.linalg.norm(p[0]-[1,0])>1e-9 or np.linalg.norm(p[-1]-[1,0])>1e-9 or np.min(np.linalg.norm(p,axis=1))>1e-9:raise ValueError('Expected TE=(1,0) and LE=(0,0)')
    ring=p[:-1];a=ring;b=np.roll(ring,-1,axis=0)
    if np.any(np.linalg.norm(b-a,axis=1)<1e-12):raise ValueError('Duplicate contour vertices')
    area=.5*float(np.sum(a[:,0]*b[:,1]-b[:,0]*a[:,1]))
    if area<=1e-8:raise ValueError('Expected counterclockwise nonzero section area')
    def cross(v,w):return v[...,0]*w[...,1]-v[...,1]*w[...,0]
    v=b-a;delta=a[None,:,:]-a[:,None,:]
    o1=cross(v[:,None,:],delta);o2=cross(v[:,None,:],b[None,:,:]-a[:,None,:])
    o3=cross(v[None,:,:],-delta);o4=cross(v[None,:,:],b[:,None,:]-a[None,:,:])
    hits=(o1*o2 < -1e-20)&(o3*o4 < -1e-20)
    if np.any(hits):raise ValueError('Self-intersecting normalized contour')
    return {'closed':True,'counterclockwise':True,'proper_self_intersections':0,'normalized_area':area,'coordinate_count':len(p)}

def make_law(design):
    validate_design(design,require_current_envelope=True)
    controls=derived(design);profiles,_=extract_profiles()
    refs=deform_profiles(profiles,controls['chord_scale'],controls['thickness_ratio_multiplier'],True)
    return SmoothSections(refs,controls['settings'])

def radius_at(law,s):
    candidates=[]
    for h,family in zip(law.homogeneous(float(s)),law.families):
        cp=h[:,:2]/h[:,2,None];cp[:,0]+=law.settings['guide_radius_mm']
        segment={'degree':3,'knots':family[0].t,'control_points_mm':cp,'weights':h[:,2]}
        candidates.append(np.linalg.norm(farthest_spline_point(segment)))
    return float(max(candidates))/1000.

def export_geometry(design,station_count=17,points_per_side=100):
    if type(station_count) is not int or station_count<5 or station_count%2!=1:raise ValueError('Odd station count >=5 required')
    law=make_law(design);profiles=law.profiles(station_count);sgrid=np.linspace(0.,1.,station_count)
    h=design['height_mm']/1000.;weights=np.full(station_count,h/(station_count-1));weights[[0,-1]]*=.5
    records=[]
    def reference_point(s):
        values=law.homogeneous(float(s));segments=[{'type':'bspline','degree':3,'knots':law.families[j][0].t.tolist(),'weights':a[:,2].tolist(),'control_points_mm':(a[:,:2]/a[:,2,None]).tolist()} for j,a in enumerate(values)]
        le=np.array(chord_frame({'segments':segments})['nose_mm']);anchor,er,et=frame(float(s),law.settings)
        return (anchor+.75*le[0]*er+.75*le[1]*et)/1000.
    for index,(s,profile) in enumerate(zip(sgrid,profiles)):
        shape=section_shape(profile,points_per_side);anchor,er,et=frame(float(s),law.settings)
        ec=np.array(shape['chord_direction_local'])@np.array([er,et]);en=np.array(shape['normal_direction_local'])@np.array([er,et]);span=np.array([0.,1.,0.])
        basis=np.column_stack([ec,en,span])
        if not np.allclose(basis.T@basis,np.eye(3),atol=1e-12) or np.linalg.det(basis)<.999999:raise ValueError('Invalid strip frame')
        le=np.array(shape['leading_edge_local_mm']);le_world=(anchor+le[0]*er+le[1]*et)/1000.
        quarter=le_world+.25*shape['chord_m']*ec
        eps=1e-5;lo=max(0.,s-eps);hi=min(1.,s+eps);derivative=(reference_point(hi)-reference_point(lo))/(hi-lo)
        tangent=derivative/np.linalg.norm(derivative)
        projected=ec-(ec@tangent)*tangent;projected/=np.linalg.norm(projected)
        records.append({'station':index,'s':float(s),'height_m':float(s*h),'height_integration_weight_m':float(weights[index]),'shape':shape,'leading_edge_m':le_world.tolist(),'trailing_edge_m':(anchor/1000.).tolist(),'quarter_chord_m':quarter.tolist(),'quarter_chord_radius_m':float(np.hypot(quarter[0],quarter[2])),'quarter_chord_azimuth_rad':float(np.arctan2(quarter[2],quarter[0])),'strip_frame':{'chord':ec.tolist(),'normal':en.tolist(),'span':span.tolist()},'reference_line_tangent':tangent.tolist(),'reference_line_arclength_per_height':float(np.linalg.norm(derivative)/h),'lifting_line_projected_chord':projected.tolist(),'outer_section_radius_m':radius_at(law,float(s))})
    reference=[]
    for count in [17,33,65]:
        grid=np.linspace(0.,1.,count);r=np.array([radius_at(law,float(s)) for s in grid])
        reference.append({'height_samples':count,'sampled_blade_outer_radius_m':float(max(r)),'active_swept_area_m2':float(2*h*np.trapezoid(r,grid))})
    last=reference[-1];prior=reference[-2]
    return {'schema_version':1,'model':VERSION,'design':design,'geometry_hash':digest({k:v for k,v in design.items() if k!='name'}),'units':'SI','rotation_axis':[0.,-1.,0.],'blade_count':design['parameters']['blade_count'],'blade_phase_offsets_rad':(np.arange(design['parameters']['blade_count'])*2*np.pi/design['parameters']['blade_count']).tolist(),'active_blade_height_m':h,'sampled_blade_volume_m3':float(sum(r['height_integration_weight_m']*r['shape']['quality']['normalized_area']*r['shape']['chord_m']**2 for r in records)),'stations':records,'reference_geometry':{'definition':'active_blade_outer_swept_envelope_v1_provisional','radius_m':last['sampled_blade_outer_radius_m'],'area_m2':last['active_swept_area_m2'],'quadrature':reference,'relative_area_change_last_refinement':abs(last['active_swept_area_m2']-prior['active_swept_area_m2'])/last['active_swept_area_m2'],'relative_radius_change_last_refinement':abs(last['sampled_blade_outer_radius_m']-prior['sampled_blade_outer_radius_m'])/last['sampled_blade_outer_radius_m']},'applicability':{'horizontal_strip_geometry_ready':True,'polar_data_ready':False,'unsteady_validated':False,'lifting_line_status':'Reference line exported; normal-plane section reconstruction/applicability not validated','span_integration':'DMS horizontal strips use dY weights; do not multiply by the reference-line arc-length ratio without a separately derived inclination model','scope':'Geometric aerodynamic input only; no force, power, induction, polar or experimental aerodynamic validation.'}}
