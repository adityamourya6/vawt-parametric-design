"""Exact compatible rational sections; intermediate poles are dependent variables."""
import copy
import numpy as np
from scipy.interpolate import BSpline
from helical_thickness import arc_as_nurbs
from profile_placement import curve


def align_profiles(profiles):
    """Give joining splines the same R170-end to R100-end direction."""
    result=copy.deepcopy(profiles)
    for profile in result:
        target=curve(profile['segments'][0],2)[-1]
        segment=profile['segments'][2]
        ends=curve(segment,2)
        if np.linalg.norm(ends[-1]-target)<np.linalg.norm(ends[0]-target):
            segment['control_points_mm']=segment['control_points_mm'][::-1]
            segment['weights']=segment['weights'][::-1]
            lo,hi=segment['knots'][0],segment['knots'][-1]
            segment['knots']=[lo+hi-t for t in segment['knots'][::-1]]
    return result


def compatible_segments(segments):
    splines=[]
    for segment in segments:
        s=arc_as_nurbs(segment) if segment['type']=='arc' else segment
        w=np.array(s['weights']); cp=np.array(s['control_points_mm'])
        h=np.column_stack([cp*w[:,None],w])
        if s['degree']==2:
            if len(h)!=3:
                raise ValueError('Only single-span quadratic reference arcs are supported')
            h=np.array([h[0],(h[0]+2*h[1])/3,(2*h[1]+h[2])/3,h[2]])
            b=BSpline([0.]*4+[1.]*4,h,3)
        elif s['degree']==3:
            b=BSpline(s['knots'],h,3)
        else:
            raise ValueError('Unsupported reference degree')
        splines.append(b)
    knots=sorted(set(float(t) for b in splines for t in b.t if 0<t<1))
    for j,b in enumerate(splines):
        for t in knots:
            count=max(int(np.sum(other.t==t)) for other in splines)
            own=int(np.sum(b.t==t))
            if count>own:
                b=b.insert_knot(t,count-own)
        splines[j]=b
    return splines


def intermediate_profiles(profiles, count=9):
    if count<5 or count%2!=1:
        raise ValueError('An odd section count >=5 must include the three reference planes')
    source=sorted(align_profiles(profiles),key=lambda p:p['height_fraction'])
    bases=[compatible_segments([p['segments'][i] for p in source]) for i in range(3)]
    result=[]
    for j,s in enumerate(np.linspace(0.,1.,count)):
        i=0 if s<=.5 else 1
        t=(s-i*.5)/.5
        blend=3*t*t-2*t*t*t
        p=copy.deepcopy(source[0 if s==0 else 1 if s==.5 else 2])
        p['name']={0.:'Sketch9',.5:'Sketch7',1.:'Sketch4'}.get(float(s),f'Section{j:02}')
        p['height_fraction']=float(s)
        p.pop('thickness_frame',None)
        p['segments']=[]
        for family in bases:
            h=(1-blend)*family[i].c+blend*family[i+1].c
            if np.any(h[:,2]<=0):
                raise ValueError('Nonpositive rational weight')
            p['segments'].append({'type':'bspline','degree':3,'knots':family[i].t.tolist(),'weights':h[:,2].tolist(),'control_points_mm':(h[:,:2]/h[:,2,None]).tolist()})
        result.append(p)
    return result


def native_sections(profiles, references):
    """Retain original reference representations; intermediate curves remain exact."""
    result=copy.deepcopy(profiles)
    for profile in result:
        ref=next((p for p in references if p['height_fraction']==profile['height_fraction']),None)
        if ref is not None:
            profile['segments']=copy.deepcopy(ref['segments'])
    return result, []
