"""Assess native arm-end coverage with refined meshes and projected contact samples."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256


def mesh_metrics(triangles, direction):
    triangles = np.asarray(triangles, dtype=float)
    direction = np.asarray(direction, dtype=float)
    if triangles.ndim != 3 or triangles.shape[1:] != (3, 3) or not np.all(np.isfinite(triangles)) or not len(triangles):
        raise ValueError('Expected finite nonempty triangles')
    if direction.shape != (3,) or not np.all(np.isfinite(direction)) or abs(np.linalg.norm(direction)-1.) > 1e-10:
        raise ValueError('Projection direction must be a unit vector')
    crosses = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])/2
    return {'area_mm2': float(np.linalg.norm(crosses, axis=1).sum()),
            'projected_area_mm2': float(np.abs(crosses @ direction).sum()),
            'triangle_count': len(triangles)}


def coverage_decision(projected_areas, expected_area, errors_mm):
    values, errors = np.asarray(projected_areas), np.asarray(errors_mm)
    if values.shape != (2,) or not np.all(np.isfinite(values)) or not np.isfinite(expected_area) or expected_area <= 0:
        raise ValueError('Expected two finite mesh areas and positive ellipse area')
    fraction = float(values[-1]/expected_area)
    change = float(abs(values[-1]-values[0])/expected_area)
    passed = bool(errors.ndim == 1 and len(errors) >= 101 and np.all(np.isfinite(errors))
                  and np.all(errors >= 0) and np.max(errors) <= 1e-4
                  and abs(fraction-1.) <= 1e-3 and change <= 1e-3)
    return fraction, change, passed


def quoted(value):
    value = str(value)
    if '\n' in value or '\r' in value:
        raise ValueError('Native macro strings cannot contain newlines')
    return '"'+value.replace('"', '""')+'"'

def face_triangles(app, doc_path, feature_name, face_index, tolerance_m, width_m, temp):
    """Export tessellation inside the CAD process to avoid per-facet COM IPC."""
    temp.mkdir(parents=True, exist_ok=False)
    mesh_path = temp/'triangles.csv'
    error_path = temp/'error.txt'
    macro_path = temp/'extract.swb'
    template = (ROOT/'tools/export_support_mesh.swb').read_text(encoding='ascii')
    replacements = {'@DOC@': quoted(doc_path), '@FEATURE@': quoted(feature_name),
                    '@FACE@': str(face_index), '@CHORD@': str(tolerance_m),
                    '@WIDTH@': str(width_m), '@MESH@': quoted(mesh_path), '@ERROR@': quoted(error_path)}
    for key, value in replacements.items():
        template = template.replace(key, value)
    macro_path.write_text(template, encoding='ascii')
    result = app.RunMacro(str(macro_path), '', 'main')
    if not result or error_path.exists() or not mesh_path.is_file():
        detail = error_path.read_text() if error_path.exists() else 'No native mesh output'
        raise RuntimeError(f'Native mesh extraction failed: {detail}; see {temp}')
    values = np.loadtxt(mesh_path, delimiter=',', ndmin=2)
    if values.shape[1] != 9:
        raise RuntimeError('Expected nine coordinates per triangle')
    return values.reshape(-1, 3, 3)*1000


def native_contact_samples(app, doc_path, feature_name, face_index, target_name, surface_type, temp):
    temp.mkdir(parents=True, exist_ok=False)
    sample_path, error_path, macro_path = temp/'samples.csv', temp/'error.txt', temp/'contacts.swb'
    template = (ROOT/'tools/export_support_contacts.swb').read_text(encoding='ascii')
    values = {'@DOC@': quoted(doc_path), '@FEATURE@': quoted(feature_name), '@FACE@': str(face_index),
              '@TARGET@': quoted(target_name), '@TYPE@': str(surface_type),
              '@SAMPLES@': quoted(sample_path), '@ERROR@': quoted(error_path)}
    for key, value in values.items():
        template = template.replace(key, value)
    macro_path.write_text(template, encoding='ascii')
    result = app.RunMacro(str(macro_path), '', 'main')
    if not result or error_path.exists() or not sample_path.is_file():
        detail = error_path.read_text() if error_path.exists() else 'No native contact output'
        raise RuntimeError(f'Native contact extraction failed: {detail}; see {temp}')
    values = np.loadtxt(sample_path, delimiter=',', ndmin=2)
    if values.shape != (101, 5) or not np.all(np.isfinite(values)) or np.any(values[:, -1] < 0):
        raise RuntimeError('Expected 101 finite contact samples')
    values[:, 1:] *= 1000
    return values


def check(run):
    if not run.isalnum():
        raise ValueError('Run must be alphanumeric')
    out = ROOT/'output/helical_supports'/run
    report_path, sample_path = out/'coverage.json', out/'coverage_samples.csv'
    mesh_path = out/'coverage_meshes.npz'
    if any(p.exists() for p in [report_path, sample_path, mesh_path]):
        raise FileExistsError('Preserve existing coverage evidence')
    native = json.loads((out/'validation.json').read_text())
    if native['accepted_native_contact_and_nonoverlap'] is not True:
        raise ValueError('Accepted native support model required')
    for name, digest in native['sha256'].items():
        if artifact_sha256(out/name) != digest:
            raise ValueError('Native artifact fingerprint mismatch')
    app = win32.GetActiveObject('SldWorks.Application')
    path = out/'rotor_supported.SLDPRT'
    doc = app.GetOpenDocumentByName(str(path))
    errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    if doc is None:
        doc = app.OpenDoc6(str(path), 1, 1, '', errors, warnings)
    if doc is None or Path(get0(doc, 'GetPathName')).resolve() != path or get0(doc, 'GetSaveFlag'):
        raise RuntimeError('Exact saved support model required; close idle models sharing its filename')
    def body(name):
        return get0(get0(doc.FeatureByName(name), 'GetFaces')[0], 'GetBody')
    n = native['design']['parameters']['blade_count']
    section_path = ROOT/'output/helical_supports/referenceaudit/section.json'
    if artifact_sha256(section_path) != native['section_sha256']:
        raise ValueError('Section reference fingerprint mismatch')
    section = json.loads(section_path.read_text())
    expected_area = np.pi*section['major_radius_mm']*section['minor_radius_mm']
    from uuid import uuid4
    temp_root = ROOT/'tmp/support_coverage'/uuid4().hex
    interfaces, rows, meshes = [], [], {}
    for index, arm_record in enumerate(native['arms']):
        arm = body(f'Component{n+1+index}')
        angle = np.radians(arm_record['heading_deg'])
        direction = np.array([np.cos(angle), 0., np.sin(angle)])
        faces = get0(arm, 'GetFaces')
        types = [get0(get0(face, 'GetSurface'), 'Identity') for face in faces]
        if sorted(types) != [4002, 4006, 4009]:
            raise RuntimeError(f'Unsupported arm topology: {types}; classify its end faces explicitly')
        for kind, surface_type in [('hub', 4002), ('blade', 4006)]:
            face = faces[types.index(surface_type)]
            levels = []
            for level, (tolerance, width) in enumerate([(5e-6, .003), (1e-6, .0015)]):
                key = f'arm{index}_{kind}_level{level}'
                triangles = face_triangles(app, path, f'Component{n+1+index}', types.index(surface_type), tolerance, width, temp_root/key)
                meshes[key] = triangles
                metrics = mesh_metrics(triangles, direction)
                metrics.update({'curve_chord_tolerance_mm': tolerance*1000, 'surface_plane_tolerance_mm': tolerance*1000, 'max_facet_width_mm': width*1000})
                levels.append(metrics)
            samples = native_contact_samples(app, path, f'Component{n+1+index}', types.index(surface_type),
                                             'ShaftAndHubs' if kind == 'hub' else f"Component{1+arm_record['target_body_index']}",
                                             surface_type, temp_root/f'arm{index}_{kind}_contacts')
            errors_mm = samples[:, -1]
            for sample in samples:
                rows.append([index, kind, int(sample[0]), *sample[1:].tolist()])
            fraction, change, passed = coverage_decision([m['projected_area_mm2'] for m in levels], expected_area, errors_mm)
            record = {'arm_index': index, 'station': arm_record['station'], 'interface': kind,
                      'native_approximate_face_area_mm2': get0(face, 'GetArea')*1e6,
                      'mesh_levels': levels, 'expected_ellipse_projected_area_mm2': expected_area,
                      'fine_projected_coverage_fraction': fraction, 'relative_projected_area_change': change,
                      'contact_sample_count': len(errors_mm), 'max_contact_error_mm': max(errors_mm), 'passed': passed}
            interfaces.append(record)
            print(run, index, kind, 'fraction', fraction, 'gap', max(errors_mm), 'pass', passed, flush=True)
    with sample_path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['arm_index', 'interface', 'facet_index', 'x_mm', 'y_mm', 'z_mm', 'target_gap_mm'])
        writer.writerows(rows)
    np.savez_compressed(mesh_path, **meshes)
    if get0(doc, 'GetSaveFlag'):
        raise RuntimeError('Coverage extraction unexpectedly dirtied the document')
    report = {'passed_sampled_interface_coverage': all(r['passed'] for r in interfaces),
              'source_validation_sha256': artifact_sha256(out/'validation.json'),
              'source_section_sha256': artifact_sha256(section_path),
              'source_native_sha256': native['sha256'], 'interfaces': interfaces,
              'criteria': {'max_native_contact_sample_error_mm': 1e-4, 'projected_area_relative_error': 1e-3, 'relative_refinement_change': 1e-3},
              'scope': 'Sampled trimmed-face contact and two-level mesh projection assessment of full elliptical cross-section coverage. Not exact continuous coverage, structural bonding, CFD mesh or performance validation.',
              'mesh_transport': 'Read-only in-process native macros; exact exported triangles retained as compressed NumPy arrays in mm',
              'sha256': {'coverage_samples.csv': artifact_sha256(sample_path), 'coverage_meshes.npz': artifact_sha256(mesh_path)}}
    report_path.write_text(json.dumps(report, indent=2))
    if not report['passed_sampled_interface_coverage']:
        raise RuntimeError('Coverage assessment failed; inspect preserved evidence')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    args = parser.parse_args()
    check(args.run)
