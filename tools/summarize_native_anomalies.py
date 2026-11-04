"""Summarize native body intersections, relations and exact spline joins."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy.interpolate import BSpline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from profile_placement import extract_profiles, curve, contour, place, frame, BASELINE
from compare_source_sketch_profiles import compare
OUT = ROOT / 'reports/helical_baseline'


def main():
    sketches, bodies, pairs = {}, {}, []
    equation_count = None
    for line in (OUT/'source_sketches/native_anomaly_audit.txt').read_text().splitlines():
        f = line.split('|')
        if f[0] == 'EQUATION_COUNT': equation_count = int(f[1])
        elif f[0] == 'SKETCH':
            name = f[1]; sketches[name] = {'filter_counts': {}, 'relation_types': [], 'children': []}
        elif f[0] == 'REL_FILTER_COUNT': sketches[name]['filter_counts'][f[1].strip()] = int(f[2])
        elif f[0] == 'RELATION': sketches[name]['relation_types'].append(int(f[2]))
        elif f[0] == 'CHILD': sketches[name]['children'].append(f[1])
        elif f[0] == 'BODY':
            body_id = int(f[1]); bodies[body_id] = {'name': f[2], 'approximate_box_mm': []}
        elif f[0] == 'BODY_BOX': bodies[body_id]['approximate_box_mm'].append(float(f[2])*1000)
        elif f[0] == 'PAIR':
            pair = {'body_ids': [int(f[1]), int(f[2])], 'operation_error': int(f[3]), 'api_error': int(f[4]), 'intersection_volumes_mm3': []}
            pairs.append(pair)
        elif f[0] == 'INTERSECTION_M3': pair['intersection_volumes_mm3'].append(float(f[1])*1e9)
    assert len(bodies) == 10 and len(pairs) == 45
    assert all(p['operation_error'] == 0 and p['api_error'] == 0 for p in pairs)
    positive = [p for p in pairs if sum(p['intersection_volumes_mm3']) > 1e-6]
    for p in positive: p['body_names'] = [bodies[i]['name'] for i in p['body_ids']]
    assert len(positive) == 3
    profiles, _ = extract_profiles()
    joins = []
    for p in profiles:
        sp = next(s for s in p['segments'] if s['type'] == 'bspline')
        spl = BSpline(sp['knots'], np.array(sp['control_points_mm']), sp['degree'])
        arcs = [s for s in p['segments'] if s['type'] == 'arc']
        checks = []
        for t in [0., 1.]:
            point = spl(t); derivative = spl.derivative()(t)
            candidates = []
            for arc in arcs:
                ends = curve(arc, 2)
                for end in ends:
                    candidates.append((np.linalg.norm(point-end), arc, end))
            gap, arc, end = min(candidates, key=lambda item: item[0])
            radius = end-np.array(arc['centre_mm'])
            tangent = np.array([-radius[1], radius[0]])
            cosine = abs(np.dot(tangent, derivative)/(np.linalg.norm(tangent)*np.linalg.norm(derivative)))
            checks.append({'spline_parameter': t, 'arc_radius_mm': arc['radius_mm'], 'endpoint_gap_mm': float(gap), 'tangent_line_difference_deg': float(np.degrees(np.arccos(np.clip(cosine, -1, 1))))})
        joins.append({'profile': p['name'], 'rounded_joins': checks})
    clouds = {p['name']: contour(p, 2001) for p in profiles}
    shape_differences = {n: compare(clouds['Sketch4'], cloud) for n, cloud in clouds.items() if n != 'Sketch4'}
    contacts, fault_counts = [], {}
    for line in (OUT/'source_sketches/native_body_contacts.txt').read_text().splitlines():
        f=line.split('|')
        if f[0]=='BODY': body_id=int(f[1])
        elif f[0]=='FAULT_COUNT': fault_counts[body_id]=int(f[1])
        elif f[0]=='FAULT_OBJECT': assert int(f[2])==0
        elif f[0]=='DISTANCE':
            assert int(f[4])==0 and float(f[3])>=0
            contacts.append({'body_ids':[int(f[1]),int(f[2])], 'distance_mm':float(f[3])*1000})
    assert len(contacts)==45 and len(fault_counts)==10 and not any(fault_counts.values())
    touching=[c for c in contacts if c['distance_mm']<1e-7]
    assert len(touching)==12
    chains=[]
    for line in (OUT/'source_sketches/native_loft_pickpoints.txt').read_text().splitlines():
        f=line.split('|')
        if f[0]=='CHAIN': chains.append([])
        elif f[0]=='POINT': chains[-1].append([float(v)*1000 for v in f[2:]])
    assert len(chains)==3 and all(len(c)==3 for c in chains)
    connector_checks=[]
    for chain_id,chain in enumerate(chains):
        label=['sharp_guide_corner','R170_arc_spline_join','R100_arc_spline_join'][chain_id]
        errors=[]
        for point,p in zip(chain,reversed(profiles)):
            s=p['height_fraction']
            if chain_id==0: expected=frame(s,BASELINE)[0]
            else:
                radius=170 if chain_id==1 else 100
                arc=next(a for a in p['segments'] if a['type']=='arc' and abs(a['radius_mm']-radius)<1e-8)
                ends=curve(arc,2)
                endpoint=ends[np.argmax(np.linalg.norm(ends,axis=1))]
                expected=place([endpoint],s,BASELINE)[0]
            errors.append(float(np.linalg.norm(np.array(point)-expected)))
        assert max(errors)<1e-7
        connector_checks.append({'chain_index':chain_id,'landmark':label,'profile_order':['Sketch4','Sketch7','Sketch9'],'world_points_mm':chain,'landmark_match_errors_mm':errors})
    result = {'units': 'mm', 'native_equation_count': equation_count, 'sketch_relations': sketches,
              'bodies': bodies, 'body_pairs_tested': len(pairs), 'positive_intersections': positive,
              'native_spline_join_checks': joins, 'rigid_profile_comparisons_to_top': shape_differences,
              'body_fault_counts': fault_counts,'touching_body_pairs':touching,'native_loft_connectors':connector_checks,
              'limits': ['Boolean tests used temporary body copies only; no features were changed.', 'Zero minimum distance proves at least one common point, not a complete conformal interface.', 'Body boxes are approximate kernel boxes, not exact extents.', 'Rigid profile comparisons use sampled nearest points and local ICP, not a proof of the globally best rigid alignment.', 'Connector chains are extracted and landmark-checked; a new native loft has not yet been rebuilt and compared.']}
    (OUT/'native_anomaly_summary.json').write_text(json.dumps(result, indent=2))
    print(json.dumps({k:v for k,v in result.items() if k not in ['bodies','sketch_relations']}, indent=2))


if __name__ == '__main__': main()
