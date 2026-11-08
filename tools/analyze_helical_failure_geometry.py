"""Check unchanged input bounds and constructive profile/guide feasibility."""
import json
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial import Polynomial
from scipy.interpolate import PPoly
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import load_design
from profile_placement import curve, extract_profiles
from screen_helical_envelope import radial_upper
from verify_helical_candidate import artifact_sha256


def ordered_segments(profile, original):
    segments = original['segments']
    indices = [next(i for i,s in enumerate(segments) if s['type']=='arc' and abs(s['radius_mm']-170)<1e-6),
               next(i for i,s in enumerate(segments) if s['type']=='bspline'),
               next(i for i,s in enumerate(segments) if s['type']=='arc' and abs(s['radius_mm']-100)<1e-6)]
    result, previous = [], np.zeros(2)
    for index in indices:
        segment = profile['segments'][index]
        ends = curve(segment,2)
        sign = 1 if np.linalg.norm(ends[0]-previous) <= np.linalg.norm(ends[-1]-previous) else -1
        previous = ends[-1] if sign==1 else ends[0]
        result.append((segment,sign))
    return result


def polygon(segments, samples=301):
    arrays = [curve(s,samples)[::sign] for s,sign in segments]
    return np.concatenate([arrays[0],arrays[1][1:],arrays[2][1:]])


def star_numerator_minimum(segment, sign, centre):
    cp,w = np.array(segment['control_points_mm']),np.array(segment['weights'])
    knots,p = segment['knots'],segment['degree']
    pieces = [PPoly.from_spline((knots,a,p)) for a in [cp[:,0]*w,cp[:,1]*w,w]]
    minima = []
    for index,(a,b) in enumerate(zip(knots[:-1],knots[1:])):
        if b<=a:
            continue
        x,y,weight = [Polynomial(piece.c[:,index][::-1]) for piece in pieces]
        numerator = sign*((x-centre[0]*weight)*(y.deriv()*weight-y*weight.deriv())
                         -(y-centre[1]*weight)*(x.deriv()*weight-x*weight.deriv()))
        points = [0.,b-a]
        for r in numerator.deriv().roots():
            if abs(r.imag)<1e-8 and 0<r.real<b-a:
                points.append(float(r.real))
        minima.append(float(np.min(numerator(points))))
    return min(minima)


def profile_radius_bound(profile, radius):
    bounds = []
    for s in profile['segments']:
        cp,w = np.array(s['control_points_mm']),np.array(s['weights'])
        points = np.zeros((len(cp),2,3))
        points[:,:,0] = (radius+cp[:,0])[:,None]
        points[:,:,2] = cp[:,1,None]
        points[:,1,1] = 1.
        p=s['degree']
        spec={'weights':np.repeat(w[:,None],2,axis=1).tolist(),'control_points_mm':points.tolist(),
              'degree_u':p,'degree_v':1,'knots_u':s['knots'],'knots_v':[0,0,1,1],
              'parameter_bounds':[s['knots'][p],s['knots'][-p-1],0,1]}
        bounds.append(radial_upper(spec,4)[-1]+1e-7)
    return max(bounds)


def main():
    originals = {p['name']:p for p in extract_profiles()[0]}
    cases = []
    for number in [3,4,5,6]:
        case=f'doe1105c{number:02}'
        source=ROOT/'output/native_loft_reconstruction'/case
        input_path=ROOT/f'designs/helical_sweep_20261105/{case}.json'
        design=load_design(input_path)
        data=json.loads((source/'inputs.json').read_text())
        assert data['design']['parameters']==design['parameters']
        ordered=[ordered_segments(p,originals[p['name']]) for p in data['profiles']]
        polygons=[polygon(p) for p in ordered]
        points=np.concatenate([p[:-1] for p in polygons])
        edges=np.concatenate([np.diff(p,axis=0) for p in polygons])
        lengths=np.linalg.norm(edges,axis=1)
        matrix=np.column_stack([edges[:,1]/lengths,-edges[:,0]/lengths,np.ones(len(edges))])
        bounds=(points[:,0]*edges[:,1]-points[:,1]*edges[:,0])/lengths
        solution=linprog([0,0,-1],A_ub=matrix,b_ub=bounds,bounds=[(None,None)]*3,method='highs')
        if not solution.success or solution.x[2]<=0:
            raise RuntimeError('No common positive star kernel was found')
        centre=solution.x[:2]
        checks=[]
        for profile,segments,points in zip(data['profiles'],ordered,polygons):
            angle=np.unwrap(np.arctan2(points[:,1]-centre[1],points[:,0]-centre[0]))
            minima=[star_numerator_minimum(s,sign,centre) for s,sign in segments]
            checks.append({'profile':profile['name'],'closed_endpoint_gap_mm':float(np.linalg.norm(points[0]-points[-1])),
                           'polar_winding_number':float((angle[-1]-angle[0])/(2*np.pi)),
                           'minimum_oriented_rational_star_numerators':minima,
                           'positive_weights':all(min(s['weights'])>0 for s,sign in segments),
                           'profile_radial_upper_mm':profile_radius_bound(profile,design['parameters']['guide_radius_mm'])})
        passed=all(min(p['minimum_oriented_rational_star_numerators'])>0 and p['positive_weights']
                   and abs(p['polar_winding_number']-1)<1e-8 and p['closed_endpoint_gap_mm']<1e-7 for p in checks)
        upper=max(p['profile_radial_upper_mm'] for p in checks)
        cases.append({'case':case,'approved_input_bounds_pass':True,'input_sha256':artifact_sha256(input_path),
                      'native_inputs_sha256':artifact_sha256(source/'inputs.json'),
                      'positive_affine_determinant':design['parameters']['chord_scale']**2*design['parameters']['thickness_ratio_multiplier'],
                      'common_star_centre_local_mm':centre.tolist(),'sampled_common_star_kernel_margin_mm':float(solution.x[2]),
                      'rational_span_extrema_star_check_passed':passed,'profiles':checks,
                      'constructive_radial_morph_upper_mm':upper,'outer_radius_limit_mm':design['outer_radius_limit_mm'],
                      'constructive_radial_clearance_mm':design['outer_radius_limit_mm']-upper,
                      'scope':'Constructive alternative radial profile interpolation with the same three exact profiles and analytic sharp guide. Not the original native loft, a recovered CAD model, or formal interval-arithmetic certification.'})
        print(case,'star check',passed,'alternative upper',upper,flush=True)
    target=ROOT/'output/helical_failure_audit/20261105/constructive_geometry.json'
    if target.exists():
        raise FileExistsError(target)
    target.write_text(json.dumps({'cases':cases,
        'method':'A common interior star centre is proposed by a linear program on sampled tangent halfplanes. Its oriented star numerator positivity is then checked at endpoints and polynomial stationary points of every rational knot span; positive rational weights and winding one establish radial-profile regularity numerically. Positive smoothstep interpolation of radial functions preserves the three input profiles and sharp guide, and the convex norm bounds all intermediate radii by the largest input-profile hull bound.',
        'limits':'Numerical polynomial extrema are not formal interval arithmetic. This is constructive geometric feasibility evidence for an alternative interpolation, not proof that SOLIDWORKS can realize its specific three-profile loft recipe or that the production generator is repaired.'},indent=2))


if __name__=='__main__':
    main()
