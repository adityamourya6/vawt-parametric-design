"""Export accepted CAD inputs without opening or modifying native models.

Run from the repository root: python -m aero.export_study OUTPUT_DIRECTORY
"""
import hashlib
import json
from pathlib import Path
import sys
from aero.geometry import export_geometry


def export_study(destination):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=False)
    registry = Path('output/direct_surface_studies/directg1rest1109/all_eleven_cases.json')
    rows = []
    for case in json.loads(registry.read_text())['cases']:
        if not case['accepted']:
            continue
        source = Path(case['native_part']).parent
        design = json.loads((source / 'inputs.json').read_text())['design']
        geometry = export_geometry(design)
        native = json.loads((source / 'validation.json').read_text())['solid']['volume_m3']
        error = abs(geometry['sampled_blade_volume_m3'] / native - 1)
        if error > .002:
            raise ValueError(f'{case["case"]}: section integration differs from CAD by {error:.3%}')
        geometry['cad_consistency'] = {'native_volume_m3': native,
            'relative_sampled_volume_error': error, 'acceptance_tolerance': .002,
            'scope': 'Integrated section volume consistency; not a new native surface or aerodynamic validation'}
        sources = [registry, source / 'inputs.json', source / 'validation.json',
            *Path('reports/helical_baseline/source_sketches').glob('*.dxf'),
            Path('reports/helical_baseline/source_sketches/native_construction_details.json'), Path('profile_placement.py'),
            Path('helical_thickness.py'), Path('helical_sections.py'),
            Path('helical_smooth_sections.py'), Path('aero/geometry.py')]
        geometry['source_text_sha256_lf'] = {p.as_posix(): hashlib.sha256(
            p.read_bytes().replace(b'\r\n', b'\n')).hexdigest() for p in sources if p.is_file()}
        (out / (case['case'] + '.json')).write_text(json.dumps(geometry, indent=2, allow_nan=False))
        rows.append({'case': case['case'], 'stations': len(geometry['stations']),
            'relative_volume_error': error, 'polar_data_ready': False})
    (out / 'summary.json').write_text(json.dumps(rows, indent=2))
    return rows


if __name__ == '__main__':
    print(json.dumps(export_study(sys.argv[1]), indent=2))
