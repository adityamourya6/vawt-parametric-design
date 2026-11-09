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
from profile_placement import curve, extract_profiles, place
from helical_design import connector_targets, derived, load_design
from helical_thickness import deform_profiles, deformation_checks
from native_twist_guide import equation_guide, interpolated_guide, validate_native_guide

# The native helix's curve representation is an approximation. Parameter trials
# measured 2.55e-5 mm residual even with exact analytic section anchors.
GUIDE_TOLERANCE_MM = 1e-4


def get0(obj, name):
    value = getattr(obj, name)
    return value() if callable(value) and not hasattr(value, '_oleobj_') else value


def build_profiles(app, run, build_loft=False, design_path=None, force_rational=False, force_equation_guide=False, force_spline_guide=False, diagnostic_cubic_profiles=False, section_count=3, smooth_sections=False):
    """Create exact native arcs/B-splines in a fresh part; never edit the source."""
    design = load_design(design_path)
    controls = derived(design)
    settings = controls['settings']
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
        fractions = np.linspace(0., 1., section_count)
        planes = {float(s): ('MidDatum' if s==.5 else 'TopDatum' if s==1. else f'SectionDatum{j:02}') for j,s in enumerate(fractions) if s>0}
        planes[0.] = 'Top Plane'
        for s, name in planes.items():
            if s==0:
                continue
            height=settings['height_mm']*s/1000.
            select('Top Plane')
            feature = doc.FeatureManager.InsertRefPlane(8, height, 0, 0., 0, 0.)
            if feature is None:
                raise RuntimeError(f'Plane creation failed: {name}')
            feature.Name = name
        profiles, _ = extract_profiles()
        originals = profiles
        multiplier = controls['thickness_ratio_multiplier']
        profiles = deform_profiles(originals, controls['chord_scale'], multiplier, force_rational)
        if diagnostic_cubic_profiles:
            from helical_profile_diagnostics import cubic_profiles
            profiles, representation_checks = cubic_profiles(profiles)
            (out/'profile_representation_checks.json').write_text(json.dumps(representation_checks,indent=2))
        thickness_checks = deformation_checks(originals, profiles, controls['chord_scale'], multiplier)
        (out / 'inputs.json').write_text(json.dumps({'design': design, 'derived': controls, 'settings': settings, 'profiles': profiles, 'force_rational_arcs': force_rational, 'force_equation_guide': force_equation_guide, 'force_spline_guide': force_spline_guide}, indent=2))
        (out / 'thickness_checks.json').write_text(json.dumps(thickness_checks, indent=2))
        if section_count != 3:
            from helical_sections import intermediate_profiles, native_sections, align_profiles
            references = align_profiles(profiles)
            if smooth_sections:
                from helical_smooth_sections import SmoothSections
                profiles = SmoothSections(references, settings).profiles(section_count)
                section_checks = []
            else:
                profiles, section_checks = native_sections(intermediate_profiles(profiles, section_count), references)
            (out/'section_representation_checks.json').write_text(json.dumps(section_checks, indent=2))
            inputs_path = out/'inputs.json'
            data = json.loads(inputs_path.read_text())
            data.update(section_count=section_count, construction='tangent_preserving_sections_v1' if smooth_sections else 'experimental_homogeneous_smoothstep_sections', profiles=profiles)
            inputs_path.write_text(json.dumps(data, indent=2))
        if diagnostic_cubic_profiles:
            inputs_path = out/'inputs.json'
            diagnostic_inputs = json.loads(inputs_path.read_text())
            diagnostic_inputs['diagnostic_cubic_profiles'] = True
            diagnostic_inputs['diagnostic_scope'] = 'Approximate input representation only; no production acceptance or automatic fallback.'
            inputs_path.write_text(json.dumps(diagnostic_inputs,indent=2))
        checks = []
        for profile in reversed(profiles):
            name, s = profile['name'], profile['height_fraction']
            stage = f'{name}|select_plane'
            select(planes[s])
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
                points = to_sketch(place(curve(arc, 3), s, settings) / 1000.)
                segment = manager.Create3PointArc(*points[[0, 2, 1]].ravel().tolist())
                if segment is None:
                    raise RuntimeError('Arc creation failed')
            spline_errors = []
            for index, spline in enumerate(a for a in profile['segments'] if a['type'] == 'bspline'):
                cp = to_sketch(place(spline['control_points_mm'], s, settings) / 1000.)
                weights = np.array(spline['weights'])
                rational = bool(np.any(weights != 1.))
                coordinates = np.column_stack([cp, weights]) if rational else cp
                data = get0(manager, 'CreateSplineParamData')
                data._FlagAsMethod('SetControlPoints', 'SetKnotPoints')
                for prop, value in [('Dimension', 4 if rational else 3), ('Order', spline['degree']+1), ('ControlPointsCount', len(cp)), ('Periodic', False)]:
                    stage = f'{name}|spline{index}|set_{prop}'
                    setattr(data, prop, value)
                stage = f'{name}|spline{index}|set_control_points'
                if not data.SetControlPoints(win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, coordinates.ravel().tolist())):
                    raise RuntimeError('Control points rejected')
                stage = f'{name}|spline{index}|set_knots'
                if not data.SetKnotPoints(win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, spline['knots'])):
                    raise RuntimeError('Knots rejected')
                stage = f'{name}|spline{index}|create_spline'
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
                expected = to_sketch(place(curve(spline, 101), s, settings) / 1000.)
                error = float((np.linalg.norm(observed - expected, axis=1)*1000.).max())
                if error > 1e-7:
                    raise RuntimeError(f'Native spline comparison failed: {error} mm')
                spline_errors.append(error)
            segments = get0(sketch, 'GetSketchSegments')
            if len(segments) != 3:
                raise RuntimeError(f'Expected three profile segments, got {len(segments)}')
            checks.append({'profile': name, 'segment_count': len(segments), 'sample_count': 101*len(spline_errors), 'spline_max_error_mm': max(spline_errors), 'spline_errors_mm': spline_errors})
            manager.AddToDB = False
            stage = f'{name}|close_and_name_sketch'
            manager.InsertSketch(True)
            doc.FeatureByPositionReverse(0).Name = f'Profile_{name}'
            record('PROFILE_VERIFIED', checks[-1])
        loft_checks = None
        if build_loft:
            if force_equation_guide:
                stage = 'equation_guide'
                guide, guide_name, guide_type, expressions = equation_guide(doc, manager, settings)
                guide_kind = 'native_equation_3d'
            elif controls['twist_distribution'] != 0 or force_spline_guide:
                stage = 'interpolated_guide'
                guide, guide_name, guide_type, expressions = interpolated_guide(doc, manager, settings)
                guide_kind = 'native_interpolated_3d'
            else:
                stage = 'guide_circle'
                select('TopDatum')
                manager.InsertSketch(True)
                if manager.CreateCircleByRadius(0., 0., 0., settings['guide_radius_mm']/1000.) is None:
                    raise RuntimeError('Guide circle creation failed')
                manager.InsertSketch(True)
                doc.FeatureByPositionReverse(0).Name = 'GuideCircle'
                select('GuideCircle', 'SKETCH')
                stage = 'helix'
                doc.InsertHelix(True, True, False, False, 2, settings['height_mm']/1000., controls['helix_pitch_mm']/1000., controls['helix_revolutions'], 0., float(np.radians(90-settings['top_global_angle_deg'])))
                helix = doc.FeatureByName('Helix/Spiral1')
                if helix is None:
                    raise RuntimeError('Helix creation failed')
                definition = get0(helix, 'GetDefinition')
                record('HELIX', {key: get0(definition, key) for key in ['Height', 'Pitch', 'Revolution', 'StartingAngle', 'Clockwise', 'ReverseDirection']})
                # Keep the reference-curve and edge owners alive while using the
                # dependent ICurve handle; temporary chained wrappers disconnect.
                reference_curve = get0(helix, 'GetSpecificFeature2')
                guide_edges = get0(reference_curve, 'GetSegments')
                guide_edge = guide_edges[0]
                guide = get0(guide_edge, 'GetCurve')
                guide_name, guide_type, guide_kind, expressions = 'Helix/Spiral1', 'REFERENCECURVES', 'native_constant_pitch_helix', None
            stage = 'guide_anchor_validation'
            guide_report = validate_native_guide(guide, settings, out, guide_kind, expressions, GUIDE_TOLERANCE_MM, app=app)
            guide_error = guide_report['max_anchor_error_mm']
            record('GUIDE_ANCHOR_MAX_ERROR_MM', guide_error)
            record('GUIDE_DENSE_MAX_ERROR_MM', guide_report['max_coordinate_error_mm'])
            stage = 'loft_selection'
            doc.ClearSelection2(True)
            for profile in reversed(profiles):
                s = profile['height_fraction']
                anchor = place([[0., 0.]], s, settings)[0] / 1000.
                if not doc.Extension.SelectByID2(f'Profile_{profile["name"]}', 'SKETCH', *anchor.tolist(), True, 1, null, 0):
                    raise RuntimeError('Loft profile selection failed')
            if not doc.Extension.SelectByID2(guide_name, guide_type, 0., 0., 0., True, 2, null, 0):
                raise RuntimeError('Guide selection failed')
            stage = 'create_loft'
            loft = doc.FeatureManager.InsertProtrusionBlend2(False, True, False, 1, 0, 0, 1., 1., True, True, False, 0., 0., 0, False, False, True, 0)
            if loft is None:
                raise RuntimeError('Guided loft failed')
            loft.Name = 'ReconstructedBlade'
            stage = 'loft_connectors'
            picks = get0(loft, 'GetDefinition').PickPoints
            summary = json.loads((ROOT / 'reports/helical_baseline/native_anomaly_summary.json').read_text())
            connector_errors = []
            for chain in summary['native_loft_connectors']:
                actual = np.array([get0(win32.Dispatch(point), 'ArrayData') for point in picks[chain['chain_index']]]) * 1000.
                if section_count != 3:
                    actual = actual[[0, section_count//2, section_count-1]]
                expected = np.array(connector_targets(chain, settings, controls['chord_scale'], multiplier))
                error = float(np.linalg.norm(actual - expected, axis=1).max())
                connector_errors.append(error)
                record('CONNECTOR_MAX_ERROR_MM', f'{chain["landmark"]}|{error}')
                if error > 1e-5:
                    raise RuntimeError('Loft connectors differ from transformed design landmarks')
            stage = 'solid_validation'
            rebuild = doc.ForceRebuild3(False)
            if not rebuild:
                raise RuntimeError('Native rebuild failed')
            bodies = doc.GetBodies2(0, False) or []
            if len(bodies) != 1:
                raise RuntimeError(f'Expected one solid, got {len(bodies)}')
            fault_count = get0(bodies[0], 'Check3').Count
            if fault_count:
                raise RuntimeError(f'Native body faults: {fault_count}')
            loft_checks = {'rebuild_result': rebuild, 'body_count': len(bodies), 'fault_count': fault_count, 'volume_m3': bodies[0].GetMassProperties(1.)[3], 'box_m': list(get0(bodies[0], 'GetBodyBox')), 'connector_max_errors_mm': connector_errors, 'guide_anchor_max_error_mm': guide_error, 'guide_tolerance_mm': GUIDE_TOLERANCE_MM}
            record('SOLID', loft_checks)
        stage = 'save_result'
        doc.ClearSelection2(True)
        get0(doc, 'ViewZoomtofit2')
        errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        stem = 'reconstructed_blade' if build_loft else 'reconstructed_profiles'
        for extension in (['SLDPRT', 'igs'] if build_loft else ['SLDPRT']):
            if not doc.Extension.SaveAs(str(out / f'{stem}.{extension}'), 0, 1, null, errors, warnings):
                raise RuntimeError(f'Save failed: {errors.value}, {warnings.value}')
        report = {'status': 'profiles_verified', 'checks': checks, 'scope': 'Three native sketches only; loft, solid, CFD and physical validation outstanding', 'save_errors': errors.value, 'save_warnings': warnings.value}
        if build_loft:
            report.update(status='native_solid_created', solid=loft_checks, scope='One native blade and transformed connectors checked; envelope, rotor spacing, supports, CFD and physical validation outstanding')
        report['design_name'] = design['name']
        report['outer_radius_limit_mm'] = design['outer_radius_limit_mm']
        (out / 'validation.json').write_text(json.dumps(report, indent=2))
        record('DONE', report['status'])
    except Exception as exc:
        record('FAILED', f'{stage}|{exc}')
        (out/'failure.json').write_text(json.dumps({'status': 'rejected', 'stage': stage,
            'error_type': type(exc).__name__, 'error': str(exc), 'design_name': design['name'],
            'scope': 'Fresh trial failed before complete native/radial acceptance; no reference CAD was saved.'}, indent=2))
        raise
    finally:
        log.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', action='store_true')
    parser.add_argument('--run')
    parser.add_argument('--build-profiles')
    parser.add_argument('--build-loft')
    parser.add_argument('--design', type=Path, help='Validated helical design JSON; baseline by default')
    parser.add_argument('--rational-arcs', action='store_true', help='Identity/control experiment: use exact rational arcs even at k_t=1')
    parser.add_argument('--equation-guide', action='store_true', help='Identity/control experiment: use a native equation guide even at a=0')
    parser.add_argument('--spline-guide', action='store_true', help='Identity/control experiment: use the sampled nonlinear guide path even at a=0')
    parser.add_argument('--diagnostic-cubic-profiles', action='store_true', help='Diagnostic only: approximate rational input curves by nonrational cubics within the original profile tolerance')
    parser.add_argument('--inspect-active', action='store_true')
    args = parser.parse_args()
    if args.equation_guide and args.spline_guide:
        parser.error('Choose only one forced guide representation')
    app = win32.GetActiveObject('SldWorks.Application')
    if args.inspect_active:
        doc = app.ActiveDoc
        print('active_document', get0(doc, 'GetTitle'))
        helix = doc.FeatureByName('Helix/Spiral1')
        if helix is not None:
            owner = get0(helix, 'GetSpecificFeature2')
            segments = get0(owner, 'GetSegments')
        else:
            feature = doc.FeatureByName('NonlinearGuide')
            if feature is None:
                feature = doc.FeatureByName('EquationGuide')
            if feature is None:
                raise RuntimeError('No supported guide feature in the active document')
            owner = get0(feature, 'GetSpecificFeature2')
            segments = get0(owner, 'GetSketchSegments')
        print('guide_segments', len(segments))
        for edge in segments:
            native = get0(edge, 'GetCurve')
            lo = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.)
            hi = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.)
            closed = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            periodic = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            native.GetEndParams(lo, hi, closed, periodic)
            print('guide_points_mm', [list(np.array(native.Evaluate2(float(t), 0)[:3])*1000.) for t in np.linspace(lo.value, hi.value, 3)])
            if args.design:
                settings = derived(load_design(args.design))['settings']
                for s in [1., .5, 0.]:
                    expected = place([[0., 0.]], s, settings)[0]
                    closest = np.array(native.GetClosestPointOn(*(expected/1000.).tolist())[:3])*1000.
                    print('guide_anchor_closest', s, closest.tolist(), 'error_mm', float(np.linalg.norm(closest-expected)))
    elif args.probe:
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
    elif args.build_loft and args.build_loft.isalnum():
        build_profiles(app, args.build_loft, build_loft=True, design_path=args.design, force_rational=args.rational_arcs, force_equation_guide=args.equation_guide, force_spline_guide=args.spline_guide, diagnostic_cubic_profiles=args.diagnostic_cubic_profiles)
    elif args.build_profiles and args.build_profiles.isalnum():
        build_profiles(app, args.build_profiles, design_path=args.design, force_rational=args.rational_arcs)
    elif args.run and args.run.isalnum():
        macro = ROOT / 'output/native_loft_reconstruction' / args.run / 'build_native_loft.swb'
        if not macro.is_file():
            raise FileNotFoundError(macro)
        print('macro_result', app.RunMacro(str(macro), '', 'main'), flush=True)
    else:
        parser.error('Specify --probe or an alphanumeric --run name')


if __name__ == '__main__':
    main()
