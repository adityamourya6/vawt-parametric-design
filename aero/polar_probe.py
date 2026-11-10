"""Reproducible small controlled numerical matrix on an actual CAD section.

python -m aero.polar_probe XFOIL_EXE NEW_OUTPUT_DIRECTORY
"""
import json
from pathlib import Path
import sys
from aero.polars import PolarRequest
from aero.xfoil import run_polar


def numerical_matrix(executable, destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    source = Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json')
    shape = json.loads(source.read_text())['stations'][0]['shape']
    rows = []
    for panels in (160, 240):
        for acceleration in (None, 0.):
            name = f'p{panels}_vacc_' + ('default' if acceleration is None else 'zero')
            request = PolarRequest(shape['shape_id'], 100000., panels=panels,
                iterations=400, alpha_deg=(-8., -4., 0., 4., 8.))
            result = run_polar(request, shape['coordinates'], executable, root/name,
                timeout_s=20., viscous_acceleration=acceleration)
            rows.append({'run': name, 'cache_key': result['cache_key'],
                'converged_count': result['converged_count'], 'requested_count': result['requested_count'],
                'samples': result['samples']})
            (root/'summary.json').write_text(json.dumps({'source_geometry': source.as_posix(),
                'scope': '2x2 numerical controls at identical shape, Re, alpha, transition and iteration limit. No physical validation.',
                'runs': rows}, indent=2))
            print(name, result['converged_count'], '/', result['requested_count'], flush=True)
    return rows


def representative_probe(executable, destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    rows = []
    cases = [('doe1105base', 0, 'ncrit1', {'ncrit': 1.}),
             ('doe1105base', 0, 'trip05', {'trip_top': .05, 'trip_bottom': .05}),
             ('doe1105base', 4, 'free', {}),
             ('doe1105base', 8, 'free', {}),
             ('doe1105c03', 0, 'free', {}),
             ('doe1105c02', 4, 'free', {})]
    for case, index, condition, settings in cases:
        source = Path('output/aero_foundation/20261109/accepted_sections')/(case+'.json')
        station = json.loads(source.read_text())['stations'][index]; shape = station['shape']
        name = f'{case}_s{index:02}_{condition}'
        request = PolarRequest(shape['shape_id'], 100000., panels=240,
            iterations=400, alpha_deg=(-4., 0., 4.), **settings)
        result = run_polar(request, shape['coordinates'], executable, root/name, timeout_s=20.)
        rows.append({'run': name, 'source_geometry': source.as_posix(), 's': station['s'],
            'cache_key': result['cache_key'], 'converged_count': result['converged_count'],
            'requested_count': result['requested_count'], 'samples': result['samples']})
        (root/'summary.json').write_text(json.dumps({'scope':
            'Diagnostic transition sensitivity and distinct actual sections. Forced trips and Ncrit1 are changed physical assumptions, not repairs or validated operating conditions.',
            'runs': rows}, indent=2))
        print(name, result['converged_count'], '/', result['requested_count'], flush=True)
    return rows


if __name__ == '__main__':
    function = representative_probe if len(sys.argv)>3 and sys.argv[3]=='representative' else numerical_matrix
    function(sys.argv[1], sys.argv[2])
