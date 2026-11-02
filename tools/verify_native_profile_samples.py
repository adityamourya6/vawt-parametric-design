"""Compare read-only native sketch samples with exported profile geometry.

Distances to IGES curves are sampled nearest distances, not global error bounds.
"""
from pathlib import Path
import json
import numpy as np
from scipy.spatial import cKDTree
from analyze_iges_baseline import IGES
from compare_source_sketch_profiles import read_entities, points

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/helical_baseline/source_sketches'


def main():
    sketches = {}
    for line in (OUT / 'native_profile_api_audit.txt').read_text().splitlines():
        fields = line.split('|')
        if fields[0] == 'SKETCH':
            name = fields[1]
            sketches[name] = []
        elif fields[0] == 'SEGMENT':
            segment = {'type': int(fields[2]), 'construction': fields[3] == 'True', 'points': []}
            sketches[name].append(segment)
        elif fields[0] == 'CURVE_POINT':
            segment['points'].append([float(v) * 1000 for v in fields[2:5]])
    cad = IGES(OUT / 'rotor_recheck.igs')
    results = {'units': 'mm', 'method': '201 native API samples per segment; nearest distances to 100001 samples per exported curve', 'profiles': {}}
    for name, height, face in [('Sketch4', 410., 61), ('Sketch9', 0., 31)]:
        boundary = np.concatenate([cad.curve(ref, 100001) for ref in cad.boundary_curves(face)])
        tree = cKDTree(boundary)
        dxf = read_entities(OUT / f'{name}.dxf')
        entry = []
        for seg in sketches[name]:
            # ICurve.GetEndParams on these native arcs exposes the underlying
            # full circle, not the trimmed sketch arc. Only compare splines.
            if seg['construction'] or seg['type'] != 3:
                continue
            native = np.array(seg['points'])
            world = np.column_stack([native[:, 0], np.full(len(native), height), -native[:, 1]])
            entity_type = 'SPLINE' if seg['type'] == 3 else 'ARC'
            exported = np.concatenate([points(e, 100001) for e in dxf if e['type'] == entity_type])
            entry.append({'type': entity_type, 'native_to_iges_sampled_max_mm': float(tree.query(world)[0].max()), 'native_to_dxf_sampled_max_mm': float(cKDTree(exported).query(native[:, :2])[0].max())})
        results['profiles'][name] = entry
    results['limits'] = ['Middle profile is not an end cap and is excluded from this boundary check.', 'This verifies sampled native curves; it does not decode dimension references or loft connector constraints.', 'No CAD document is modified.']
    (OUT / 'native_profile_sample_validation.json').write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
