"""Run a generated reconstruction macro or inspect the installed spline API."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from profile_placement import BASELINE, curve, extract_profiles, place


def get0(obj, name):
    value = getattr(obj, name)
    return value() if callable(value) and not hasattr(value, '_oleobj_') else value


def build_profiles(app, run):
    """Create exact native arcs/B-splines in a fresh part; never edit the source."""
    out = ROOT / 'output/native_loft_reconstruction' / run
    out.mkdir(parents=True, exist_ok=False)
    log = (out / 'build.log').open('w', encoding='utf-8', buffering=1)
    stage = 'new_part'
    def record(name, value):
        print(f'{name}|{value}', file=log, flush=True)
        print(f'{name}|{value}', flush=True)
    try:
        doc = app.NewDocument(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\Part.PRTDOT', 0, 0., 0.)
        if doc is None:
            raise RuntimeError('New part failed')
        record('NEW_PART', get0(doc, 'GetTitle'))
        manager = doc.SketchManager
        # SolidWorks exposes IDispatch without runtime type information here.
        # Mark methods explicitly so pywin32 does not invoke them as properties.
        manager._FlagAsMethod('CreateSplinesByEqnParams2')
        null = win32.VARIANT(pythoncom.VT_DISPATCH, None)
        def select(name, kind='PLANE'):
            doc.ClearSelection2(True)
            if not doc.Extension.SelectByID2(name, kind, 0., 0., 0., False, 0, null, 0):
                raise RuntimeError(f'Selection failed: {name}')
        for height, name in [(0.205, 'MidDatum'), (0.410, 'TopDatum')]:
            select('Top Plane')
            feature = doc.FeatureManager.InsertRefPlane(8, height, 0, 0., 0, 0.)
            if feature is None:
                raise RuntimeError(f'Plane creation failed: {name}')
            feature.Name = name
        profiles, _ = extract_profiles()
        (out / 'inputs.json').write_text(json.dumps({'settings': BASELINE, 'profiles': profiles}, indent=2))
        checks = []
        for profile in reversed(profiles):
            name, s = profile['name'], profile['height_fraction']
            stage = f'{name}|select_plane'
            select({0.: 'Top Plane', .5: 'MidDatum', 1.: 'TopDatum'}[s])
            manager.InsertSketch(True)
            sketch = manager.ActiveSketch
            transform = np.array(get0(sketch.ModelToSketchTransform, 'ArrayData'))
            def to_sketch(world):
                return np.asarray(world) @ transform[:9].reshape(3, 3) * transform[12] + transform[9:12]
            residual = abs(to_sketch([[0., .410*s, 0.]])[0, 2])
            record('PLANE_RESIDUAL', f'{name}|{residual}')
            if residual > 1e-8:
                raise RuntimeError('Plane direction mismatch')
            manager.AddToDB = True
            for arc in (a for a in profile['segments'] if a['type'] == 'arc'):
                stage = f'{name}|create_arc'
                points = to_sketch(place(curve(arc, 3), s, BASELINE) / 1000.)
                segment = manager.Create3PointArc(*points[[0, 2, 1]].ravel().tolist())
                if segment is None:
                    raise RuntimeError('Arc creation failed')
            spline = next(a for a in profile['segments'] if a['type'] == 'bspline')
            cp = to_sketch(place(spline['control_points_mm'], s, BASELINE) / 1000.)
            data = get0(manager, 'CreateSplineParamData')
            data._FlagAsMethod('SetControlPoints', 'SetKnotPoints')
            for prop, value in [('Dimension', 3), ('Order', 4), ('ControlPointsCount', len(cp)), ('Periodic', False)]:
                stage = f'{name}|set_{prop}'
                setattr(data, prop, value)
            stage = f'{name}|set_control_points'
            if not data.SetControlPoints(win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, cp.ravel().tolist())):
                raise RuntimeError('Control points rejected')
            stage = f'{name}|set_knots'
            if not data.SetKnotPoints(win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, spline['knots'])):
                raise RuntimeError('Knots rejected')
            stage = f'{name}|create_spline'
            created = manager.CreateSplinesByEqnParams2(data)
            if not created or len(created) != 1:
                raise RuntimeError('Expected one native spline segment')
            native_curve = get0(created[0], 'GetCurve')
            lower = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.)
            upper = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.)
            closed = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            periodic = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            native_curve.GetEndParams(lower, upper, closed, periodic)
            observed = np.array([native_curve.Evaluate2(float(t), 0)[:3] for t in np.linspace(lower.value, upper.value, 101)])
            expected = to_sketch(place(curve(spline, 101), s, BASELINE) / 1000.)
            distance = np.linalg.norm(observed - expected, axis=1) * 1000.
            error = float(distance.max())
            if error > 1e-7:
                raise RuntimeError(f'Native spline comparison failed: {error} mm')
            segments = get0(sketch, 'GetSketchSegments')
            if len(segments) != 3:
                raise RuntimeError(f'Expected three profile segments, got {len(segments)}')
            checks.append({'profile': name, 'segment_count': len(segments), 'sample_count': 101, 'spline_max_error_mm': error})
            manager.AddToDB = False
            stage = f'{name}|close_and_name_sketch'
            manager.InsertSketch(True)
            doc.FeatureByPositionReverse(0).Name = f'Profile_{name}'
            record('PROFILE_VERIFIED', checks[-1])
        stage = 'save_profiles'
        doc.ClearSelection2(True)
        get0(doc, 'ViewZoomtofit2')
        errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        if not doc.Extension.SaveAs(str(out / 'reconstructed_profiles.SLDPRT'), 0, 1, null, errors, warnings):
            raise RuntimeError(f'Save failed: {errors.value}, {warnings.value}')
        report = {'status': 'profiles_verified', 'checks': checks, 'scope': 'Three native sketches only; loft, solid, CFD and physical validation outstanding', 'save_errors': errors.value, 'save_warnings': warnings.value}
        (out / 'validation.json').write_text(json.dumps(report, indent=2))
        record('DONE', 'profiles_verified')
    except Exception as exc:
        record('FAILED', f'{stage}|{exc}')
        raise
    finally:
        log.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', action='store_true')
    parser.add_argument('--run')
    parser.add_argument('--build-profiles')
    args = parser.parse_args()
    app = win32.GetActiveObject('SldWorks.Application')
    if args.probe:
        model = app.ActiveDoc
        manager = model.SketchManager
        data = manager.CreateSplineParamData
        for obj, label, names in [
            (manager, 'SketchManager', ['CreateSplinesByEqnParams2']),
            (data, 'SplineParamData', ['Dimension', 'Order', 'SetControlPoints']),
        ]:
            print(label)
            for name in names:
                print(name, obj._oleobj_.GetIDsOfNames(name))
        print('active_document', model.GetTitle)
    elif args.build_profiles and args.build_profiles.isalnum():
        build_profiles(app, args.build_profiles)
    elif args.run and args.run.isalnum():
        macro = ROOT / 'output/native_loft_reconstruction' / args.run / 'build_native_loft.swb'
        if not macro.is_file():
            raise FileNotFoundError(macro)
        print('macro_result', app.RunMacro(str(macro), '', 'main'), flush=True)
    else:
        parser.error('Specify --probe or an alphanumeric --run name')


if __name__ == '__main__':
    main()
