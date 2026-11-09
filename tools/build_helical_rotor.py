"""Replicate a fingerprint-verified native blade into a fresh blades-only part."""
import argparse
import itertools
import json
from pathlib import Path
import sys

import numpy as np
import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import load_design, validate_design
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256


def rotation(angle):
    """Row-vector rotation: positive angle increases atan2(z,x), Y unchanged."""
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, 0., s], [0., 1., 0.], [-s, 0., c]])


def surface_samples(body):
    points = []
    for face in get0(body, 'GetFaces'):
        u0, u1, v0, v1 = get0(face, 'GetUVBounds')
        surf = get0(face, 'GetSurface')
        for u in np.linspace(u0, u1, 5):
            for v in np.linspace(v0, v1, 5):
                points.append(surf.Evaluate(float(u), float(v), 0, 0)[:3])
    return np.array(points)*1000


def build(source_run, run, design_path=None, count=None):
    if not source_run.isalnum() or not run.isalnum():
        raise ValueError('Run names must be alphanumeric')
    source = ROOT/'output/native_loft_reconstruction'/source_run
    inputs = json.loads((source/'inputs.json').read_text())
    gate_name = 'candidate_verification.json'
    if inputs.get('construction') == 'direct_g1_surface_v1':
        from authorize_direct_blade import authorize
        gate = authorize(source)
        gate_name = 'direct_rotor_source.json'
    else:
        gate = json.loads((source/gate_name).read_text())
    if gate['accepted_native_blade_and_radius'] is not True:
        raise ValueError('Source blade must pass its candidate gate')
    for name, digest in gate['sha256'].items():
        if artifact_sha256(source/name) != digest:
            raise ValueError(f'Source fingerprint mismatch: {name}')
    original = json.loads((source/'inputs.json').read_text())['design']
    design = load_design(design_path) if design_path else json.loads(json.dumps(original))
    if count is not None:
        design['parameters']['blade_count'] = count
    validate_design(design, require_current_envelope=True)
    for key in original:
        if key in ['name', 'parameters']:
            continue
        if design[key] != original[key]:
            raise ValueError(f'Source mismatch: {key}')
    for key, value in original['parameters'].items():
        if key != 'blade_count' and design['parameters'][key] != value:
            raise ValueError(f'Source geometry mismatch: {key}')
    n = design['parameters']['blade_count']
    out = ROOT/'output/helical_rotors'/run
    out.mkdir(parents=True, exist_ok=False)
    app = win32.Dispatch('SldWorks.Application')
    errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    source_path = str(source/gate.get('source_native_filename','reconstructed_blade.SLDPRT'))
    src = app.GetOpenDocumentByName(source_path)
    if src is None:
        src = app.OpenDoc6(source_path, 1, 1, '', errors, warnings)
    if src is None or get0(src, 'GetSaveFlag'):
        raise RuntimeError('Source unavailable or has unsaved changes')
    bodies = src.GetBodies2(0, False)
    if len(bodies) != 1:
        raise RuntimeError('Expected one source solid')
    body = bodies[0]
    samples = surface_samples(body)
    doc = app.NewDocument(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\Part.PRTDOT', 0, 0., 0.)
    utility = get0(app, 'GetMathUtility')
    utility._FlagAsMethod('CreateTransform')
    reports = []
    for i in range(n):
        matrix = rotation(2*np.pi*i/n)
        data = matrix.ravel().tolist()+[0., 0., 0., 1., 0., 0., 0.]
        transform = utility.CreateTransform(win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data))
        copied = get0(body, 'Copy')
        if not copied.ApplyTransform(transform):
            raise RuntimeError('Body transform failed')
        feature = doc.CreateFeatureFromBody3(copied, False, 0)
        if feature is None:
            raise RuntimeError('Body import failed')
        feature.Name = f'Blade{i+1}_{360*i/n:g}deg'
        imported = get0(get0(feature, 'GetFaces')[0], 'GetBody')
        measured = surface_samples(imported)
        expected = samples @ matrix
        error = float(np.max(np.linalg.norm(measured-expected, axis=1)))
        faults = get0(imported, 'Check3').Count
        if not np.isfinite(error) or error > 1e-6 or faults != 0:
            raise RuntimeError(f'Copy verification failed: {error}, {faults}')
        reports.append({'angle_deg': 360*i/n, 'surface_sample_count': len(samples), 'max_transform_error_mm': error, 'fault_count': faults})
    rebuilt = bool(doc.ForceRebuild3(False))
    rotor = doc.GetBodies2(0, False)
    rebuilt_faults = [get0(b, 'Check3').Count for b in rotor]
    pairs = []
    for i, j in itertools.combinations(range(len(rotor)), 2):
        p = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_VARIANT, None)
        q = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_VARIANT, None)
        distance = float(doc.ClosestDistance(rotor[i], rotor[j], p, q))*1000
        left, right = get0(rotor[i], 'Copy'), get0(rotor[j], 'Copy')
        intersections, code = left.Operations2(15901, right, 0)
        intersection_count = len(intersections or [])
        passed = distance > 1e-6 and np.isfinite(distance) and intersection_count == 0 and code in [0, 1067]
        pairs.append({'body_indices': [i, j], 'minimum_distance_mm': distance, 'closest_points_mm': [(np.array(x.value)*1000).tolist() for x in [p, q]], 'intersection_body_count': intersection_count, 'intersection_error_code': code, 'passed': bool(passed)})
    null = win32.VARIANT(pythoncom.VT_DISPATCH, None)
    for extension in ['SLDPRT', 'igs']:
        errors.value = 0
        warnings.value = 0
        if not doc.Extension.SaveAs(str(out/f'rotor.{extension}'), 0, 1, null, errors, warnings) or errors.value:
            raise RuntimeError(f'Save failed: {extension}, {errors.value}')
    upper = gate['conservative_radius_upper_mm']+1e-6
    accepted = rebuilt and len(rotor) == n and not any(rebuilt_faults) and all(p['passed'] for p in pairs) and upper <= design['outer_radius_limit_mm']
    report = {'accepted_blades_only_rotor': accepted, 'design': design, 'source_run': source_run,
        'source_gate_filename': gate_name, 'source_gate_sha256': artifact_sha256(source/gate_name),
        'source_sha256': gate['sha256'], 'rebuild_success': rebuilt, 'body_count': len(rotor), 'rebuilt_body_fault_counts': rebuilt_faults,
        'blades': reports, 'pairs': pairs,
        'conservative_radius_upper_mm': upper,
        'conservative_radial_clearance_mm': design['outer_radius_limit_mm']-upper,
        'envelope_basis': 'Source conservative bound is invariant under verified rigid rotations about global Y; Includes 1e-6 mm additional numerical transform guard.',
        'scope': 'Native blades-only multibody part. No shaft, arms, joints, manufacturing tolerances, CFD or physical validation. Source nonlinear spline precision limitations remain applicable.',
        'sha256': {f'rotor.{ext}': artifact_sha256(out/f'rotor.{ext}') for ext in ['SLDPRT', 'igs']}}
    (out/'validation.json').write_text(json.dumps(report, indent=2))
    doc.ViewZoomtofit2()
    print(json.dumps({'run': run, 'accepted': accepted, 'body_count': len(rotor), 'pairs': pairs}, indent=2))
    if not accepted:
        raise RuntimeError('Rotor checks failed; inspect saved report')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_run')
    parser.add_argument('run')
    parser.add_argument('--design')
    parser.add_argument('--count', type=int, choices=[2, 3, 4])
    args = parser.parse_args()
    build(args.source_run, args.run, args.design, args.count)
