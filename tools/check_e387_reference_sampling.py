"""Check polygon sampling of the fixed Table I PCHIP at interval subpoints."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator


def check():
    with Path('references/aero/e387_nasa_tm4062/geometry_table1.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    sides = [np.array([[float(r['x_over_c']), float(r['z_measured_over_c'])]
                       for r in rows if r['surface'] == side]) for side in ['upper', 'lower']]
    knots = np.vstack([sides[0][::-1], sides[1][1:]])
    t = np.r_[0., np.cumsum(np.linalg.norm(np.diff(knots, axis=0), axis=1))]; t /= t[-1]
    curve = PchipInterpolator(t, knots, axis=0); result = {}
    for count in [801, 16001, 32001]:
        s = np.unique(np.r_[np.linspace(0, 1, count), t]); points = curve(s); maximum = 0.
        for weight in [.25, .5, .75]:
            actual = curve((1-weight)*s[:-1]+weight*s[1:])
            linear = (1-weight)*points[:-1]+weight*points[1:]
            maximum = max(maximum, float(np.linalg.norm(actual-linear, axis=1).max()))
        result[str(count)] = maximum
    return {'metric': 'Maximum matched-parameter Euclidean distance between PCHIP and its piecewise-linear evaluation at interval quarter/midpoints; sampled diagnostic, not continuous bound',
            'maximum_distances': result, 'source_equation_changed': False}


if __name__ == '__main__':
    root = Path('output/e387_boundary_mesh/20261115')
    result = check(); (root/'input_refinement.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
