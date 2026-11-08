"""Create and independently sample a native analytic 3D twist guide."""
import csv
import json
from pathlib import Path

import numpy as np
import pythoncom
import win32com.client as win32

from helical_twist import check_guide_samples, equation_expressions, guide_points


def get0(obj, name):
    value = getattr(obj, name)
    return value() if callable(value) and not hasattr(value, '_oleobj_') else value


def equation_guide(doc, manager, settings):
    if get0(doc, 'GetUnits')[0] != 0:  # swLengthUnit_e.swMM
        raise RuntimeError('Equation guide requires the verified millimetre part template')
    doc.ClearSelection2(True)
    manager.Insert3DSketch(True)
    expressions = equation_expressions(settings)
    segment = manager.CreateEquationSpline2(*expressions, '0', '1', False, 0., 0., 0., True, True)
    if segment is None:
        raise RuntimeError('Native equation guide creation failed')
    segments = get0(manager.ActiveSketch, 'GetSketchSegments')
    if not segments or len(segments) != 1:
        raise RuntimeError('Expected one native equation guide segment')
    manager.Insert3DSketch(True)
    doc.FeatureByPositionReverse(0).Name = 'EquationGuide'
    # Closing the equation sketch rebuilds its geometry and invalidates the
    # temporary curve handle obtained while editing. Acquire the rebuilt curve.
    sketch = get0(doc.FeatureByName('EquationGuide'), 'GetSpecificFeature2')
    guide = get0(get0(sketch, 'GetSketchSegments')[0], 'GetCurve')
    return guide, 'EquationGuide', 'SKETCH', {'expressions_document_mm': expressions, 'document_length_unit_enum': 0}


def interpolated_guide(doc, manager, settings, node_count=101):
    """End-dense analytic nodes; no independently adjustable guide vertices."""
    doc.ClearSelection2(True)
    manager.Insert3DSketch(True)
    fraction = .5*(1-np.cos(np.linspace(0, np.pi, node_count)))
    points = guide_points(1-fraction, settings)/1000.
    coordinates = win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, points.ravel().tolist())
    segment = manager.CreateSpline2(coordinates, False)
    if segment is None:
        raise RuntimeError('Native interpolated guide creation failed')
    manager.Insert3DSketch(True)
    doc.FeatureByPositionReverse(0).Name = 'NonlinearGuide'
    sketch = get0(doc.FeatureByName('NonlinearGuide'), 'GetSpecificFeature2')
    segments = get0(sketch, 'GetSketchSegments')
    if not segments or len(segments) != 1:
        raise RuntimeError('Expected one native interpolated guide segment')
    guide = get0(segments[0], 'GetCurve')
    return guide, 'NonlinearGuide', 'SKETCH', {'node_count': node_count,
        'node_distribution': 'Chebyshev-Lobatto fractions from top to bottom',
        'numeric_api_units': 'metres', 'simulate_natural_ends': False,
        'law': 'theta_top + Phi*(1-s-a*s*(1-s)); nodes are dependent on the design, not free controls'}


def validate_native_guide(guide, settings, out, kind, expressions=None, tolerance_mm=1e-4, app=None):
    lo = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.)
    hi = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.)
    closed = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
    periodic = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
    guide.GetEndParams(lo, hi, closed, periodic)
    parameters = np.linspace(lo.value, hi.value, 1001)
    points = bulk_guide_samples(kind, out, parameters, app=app)
    report = check_guide_samples(points, settings, tolerance_mm)
    expected_anchors = guide_points([1., .5, 0.], settings)
    closest = np.array([guide.GetClosestPointOn(*(point/1000.).tolist())[:3] for point in expected_anchors])*1000.
    errors = np.linalg.norm(closest-expected_anchors, axis=1)
    angles = np.unwrap(np.arctan2(points[:, 2], points[:, 0]))
    report.update(kind=kind, construction=expressions, native_parameter_bounds=[lo.value, hi.value],
        sampling_transport='Read-only in-process ICurve.Evaluate2 macro; same 1001 native parameters and analytic acceptance criteria',
        anchor_expected_mm=expected_anchors.tolist(), anchor_closest_mm=closest.tolist(),
        anchor_errors_mm=errors.tolist(), max_anchor_error_mm=float(errors.max()),
        endpoint_position_max_error_mm=float(np.linalg.norm(points[[0, -1]]-expected_anchors[[0, -1]], axis=1).max()),
        sampled_top_to_bottom_angle_deg=float(np.degrees(angles[-1]-angles[0])),
        sampled_height_decreases=bool(np.all(np.diff(points[:, 1]) < 0)),
        sampled_angle_increases=bool(np.all(np.diff(angles) > 0)),
        scope='1001 native-curve samples plus closest-point checks at all three profile anchors; sampled accuracy, not a global curve-error bound')
    report['passed'] = bool(report['passed'] and errors.max() <= tolerance_mm
        and report['endpoint_position_max_error_mm'] <= tolerance_mm
        and report['sampled_height_decreases'] and report['sampled_angle_increases'])
    (out/'guide_validation.json').write_text(json.dumps(report, indent=2))
    expected = guide_points(np.clip(points[:, 1]/settings['height_mm'], 0, 1), settings)
    with (out/'guide_samples.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['native_parameter', 'x_mm', 'y_mm', 'z_mm', 'law_x_at_native_height_mm', 'law_y_mm', 'law_z_at_native_height_mm'])
        writer.writerows(np.column_stack([parameters, points, expected]).tolist())
    if not report['passed']:
        raise RuntimeError('Dense native guide validation failed')
    return report


def bulk_guide_samples(kind, out, parameters, app=None):
    """Keep identical checks while avoiding one cross-process call per sample."""
    if app is None:
        app = win32.GetActiveObject('SldWorks.Application')
    features = {'native_constant_pitch_helix': 'Helix/Spiral1',
                'native_interpolated_3d': 'NonlinearGuide', 'native_equation_3d': 'EquationGuide'}
    if kind not in features:
        raise ValueError(f'Unsupported guide kind: {kind}')
    template = (Path(__file__).with_name('export_twist_guide_samples.swb')).read_text(encoding='ascii')
    def quoted(value):
        value = str(value)
        if '\n' in value or '\r' in value:
            raise ValueError('Invalid macro string')
        return '"'+value.replace('"', '""')+'"'
    output, error, macro = out/'guide_native_bulk.csv', out/'guide_bulk_error.txt', out/'sample_native_guide.swb'
    if any(path.exists() for path in [output, error, macro]):
        raise FileExistsError('Preserve earlier native guide sampling evidence')
    values = {'@TITLE@': quoted(get0(app.ActiveDoc, 'GetTitle')), '@FEATURE@': quoted(features[kind]),
              '@ISHELIX@': 'True' if kind == 'native_constant_pitch_helix' else 'False',
              '@OUTPUT@': quoted(output), '@ERROR@': quoted(error)}
    for key, value in values.items():
        template = template.replace(key, value)
    macro.write_text(template, encoding='ascii')
    if not app.RunMacro(str(macro), '', 'main') or error.exists() or not output.exists():
        raise RuntimeError(f'Native guide bulk sampling failed: {error.read_text() if error.exists() else "no sample output"}')
    samples = np.loadtxt(output, delimiter=',', ndmin=2)
    if samples.shape != (1001, 4) or not np.all(np.isfinite(samples)) or not np.allclose(samples[:, 0], parameters, rtol=0, atol=1e-12):
        raise RuntimeError('Bulk native sample count/parameter correspondence failed')
    return samples[:, 1:]*1000
