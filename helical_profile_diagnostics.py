"""Diagnostic nonrational cubic representation of the same rational profiles."""
import copy

import numpy as np
from scipy.interpolate import BSpline

from helical_thickness import arc_as_nurbs
from profile_placement import curve


def cubic_segment(segment, tolerance_mm=1e-9):
    segment = arc_as_nurbs(segment) if segment['type']=='arc' else copy.deepcopy(segment)
    if segment['degree']==3 and all(w==1. for w in segment['weights']):
        return segment
    cp, weights = np.array(segment['control_points_mm']), np.array(segment['weights'])
    homogeneous = BSpline(segment['knots'], np.column_stack([cp*weights[:,None],weights]), segment['degree'])
    derivative = homogeneous.derivative()
    def evaluate(t):
        h, d = homogeneous(t), derivative(t)
        return h[:2]/h[2], (d[:2]*h[2]-h[:2]*d[2])/h[2]**2
    spans = []
    def refine(a,b,depth=0):
        p0,d0 = evaluate(a)
        p3,d3 = evaluate(b)
        poles = np.array([p0,p0+(b-a)*d0/3,p3-(b-a)*d3/3,p3])
        t = np.linspace(0.,1.,25)
        matrix = np.column_stack([(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3])
        actual = homogeneous(a+(b-a)*t)
        error = np.max(np.linalg.norm(matrix@poles-actual[:,:2]/actual[:,2,None],axis=1))
        if error > tolerance_mm:
            if depth >= 16:
                raise ValueError('Diagnostic cubic approximation did not converge')
            middle=(a+b)/2
            refine(a,middle,depth+1)
            refine(middle,b,depth+1)
        else:
            spans.append((a,b,poles))
    knots = np.unique(segment['knots'])
    for a,b in zip(knots[:-1],knots[1:]):
        if b>a:
            refine(float(a),float(b))
    poles = spans[0][2].tolist()
    for a,b,points in spans[1:]:
        poles.extend(points[1:].tolist())
    result = {'type':'bspline','degree':3,'knots':[spans[0][0]]*4+[a for a,b,p in spans[1:] for _ in range(3)]+[spans[-1][1]]*4,
              'weights':[1.]*len(poles),'control_points_mm':poles,
              'source':'Diagnostic cubic Hermite approximation; not an exact rational-conic replacement'}
    if np.max(np.linalg.norm(curve(segment,10001)-curve(result,10001),axis=1)) > 1e-7:
        raise ValueError('Diagnostic profile representation exceeds original curve tolerance')
    return result


def cubic_profiles(profiles):
    result = copy.deepcopy(profiles)
    checks = []
    for old,new in zip(profiles,result):
        new['segments'] = []
        for index,segment in enumerate(old['segments']):
            converted = cubic_segment(segment)
            error = float(np.max(np.linalg.norm(curve(segment,10001)-curve(converted,10001),axis=1)))
            checks.append({'profile':old['name'],'segment':index,'sample_count':10001,
                           'max_representation_error_mm':error,'control_point_count':len(converted['control_points_mm'])})
            new['segments'].append(converted)
    return result,checks
