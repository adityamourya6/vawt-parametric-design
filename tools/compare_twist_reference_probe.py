"""Record whether the reference-curve wrapper changes the identity result."""
import json
from pathlib import Path

import numpy as np

from analyze_iges_baseline import IGES

ROOT = Path(__file__).resolve().parents[1]


def main():
    out = ROOT/'output/native_loft_reconstruction/twist06refidentity'
    target = out/'feature_wrapper_comparison.json'
    if target.exists():
        raise FileExistsError('Preserve the comparison')
    probe = IGES(out/'reconstructed_blade.igs')
    plain = IGES(ROOT/'output/native_loft_reconstruction/twist06identity/reconstructed_blade.igs')
    reference = IGES(ROOT/'reports/helical_baseline/source_sketches/rotor_recheck.igs')
    rows = []
    for a, b in [(67, 63), (105, 101)]:
        points = probe.nurbs_surface(a, n=101)[0]
        other, original = plain.nurbs_surface(b, n=101)[0], reference.nurbs_surface(b, n=101)[0]
        rows.append({'probe_surface': a, 'reference_surface': b, 'samples': 101*101,
            'max_wrapper_to_plain_mm': float(np.linalg.norm(points-other, axis=-1).max()),
            'max_wrapper_to_original_reference_mm': float(np.linalg.norm(points-original, axis=-1).max())})
    report = {'rows': rows, 'method': 'Corresponding normalized UV grid; no spatial alignment',
        'conclusion': 'Reference-curve selection does not remove the spline-guide loft representation difference. Production retains the original native helix for a=0.'}
    target.write_text(json.dumps(report, indent=2)); print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
