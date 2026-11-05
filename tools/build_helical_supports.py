"""Trim dependent elliptical arms against native blade and central-body solids."""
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
from profile_placement import twist_angle_deg
from helical_design import derived
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256


def array(values):
    return win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(values))


def boolean(left, right, operation):
    result, error = get0(left, 'Copy').Operations2(operation, get0(right, 'Copy'), 0)
    if error not in [0, 1067]:
        raise RuntimeError(f'Boolean error {error}')
    return [win32.Dispatch(b) for b in (result or [])]


def distance(doc, left, right):
    p = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_VARIANT, None)
    q = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_VARIANT, None)
    value = float(doc.ClosestDistance(left, right, p, q))*1000
    if not np.isfinite(value) or value < 0:
        raise RuntimeError('Native distance query failed')
    return value


def arm_frame(station_y, settings, section, azimuth_deg):
    heading = float(twist_angle_deg(station_y/410., settings))+section['heading_offset_from_baseline_guide_deg']+azimuth_deg
    a = np.radians(heading)
    radial = np.array([np.cos(a), 0., np.sin(a)])
    tangent = np.array([-np.sin(a), 0., np.cos(a)])
    # Starting inside the hub gives one outward component after trimming.
    centre = np.array([0., station_y, 0.])+tangent*section['section_tangential_offset_mm']
    return heading, centre, radial, tangent


def radial_bound(body, heading_deg=0.):
    """Enclose radial/tangential projections using native extreme-point queries."""
    a = np.radians(heading_deg)
    axes = [np.array([np.cos(a), 0., np.sin(a)]), np.array([-np.sin(a), 0., np.cos(a)])]
    bounds = []
    for axis in axes:
        extrema = []
        for sign in [-1., 1.]:
            result = body.GetExtremePoint(*(axis*sign).tolist(), 0., 0., 0.)
            if not result[0] or not np.all(np.isfinite(result[1:])):
                raise RuntimeError('Extreme-point query failed')
            extrema.append(abs(np.array(result[1:])@axis)*1000)
        bounds.append(max(extrema))
    return float(np.hypot(*bounds)+1e-6)


def build(rotor_run, run):
    if not rotor_run.isalnum() or not run.isalnum():
        raise ValueError('Run names must be alphanumeric')
    source = ROOT/'output/helical_rotors'/rotor_run
    gate = json.loads((source/'validation.json').read_text())
    if not gate['accepted_blades_only_rotor']:
        raise ValueError('Accepted blades-only source required')
    for name, digest in gate['sha256'].items():
        if artifact_sha256(source/name) != digest:
            raise ValueError('Source fingerprint mismatch')
    section_path = ROOT/'output/helical_supports/referenceaudit/section.json'
    section = json.loads(section_path.read_text())
    provenance_path = section_path.with_name('provenance.json')
    provenance = json.loads(provenance_path.read_text())
    inspection_path = section_path.with_name('reference_inspection.SLDPRT')
    if artifact_sha256(inspection_path) != provenance['inspection_copy_sha256']:
        raise ValueError('Inspection reference fingerprint mismatch')
    out = ROOT/'output/helical_supports'/run
    out.mkdir(parents=True, exist_ok=False)
    app = win32.GetActiveObject('SldWorks.Application')
    errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    def open_part(path):
        doc = app.GetOpenDocumentByName(str(path))
        if doc is None:
            doc = app.OpenDoc6(str(path), 1, 1, '', errors, warnings)
        if doc is None or Path(get0(doc, 'GetPathName')).resolve() != path.resolve():
            raise RuntimeError(f'Cannot open exact part {path}; native error {errors.value}. Close idle parts sharing its filename before retrying.')
        return doc
    src = open_part(source/'rotor.SLDPRT')
    if src is None or get0(src, 'GetSaveFlag'):
        raise RuntimeError('Source rotor unavailable or dirty')
    reference = open_part(inspection_path)
    if not reference.FeatureManager.EditRollback(1, '') or not reference.ForceRebuild3(False):
        raise RuntimeError('Inspection copy rollback failed')
    central = next(b for b in reference.GetBodies2(0, False) if b.Name == section['central_body_name'])
    doc = app.NewDocument(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\Part.PRTDOT', 0, 0., 0.)
    def add(body, name):
        feature = doc.CreateFeatureFromBody3(get0(body, 'Copy'), False, 0)
        if feature is None:
            raise RuntimeError('Body import failed')
        feature.Name = name
        return get0(get0(feature, 'GetFaces')[0], 'GetBody')
    hub = add(central, 'ReferenceShaftAndHubs')
    # Identify source bodies by their geometry against the recorded rotations.
    blades = [add(b, f'Blade{i+1}') for i, b in enumerate(src.GetBodies2(0, False))]
    modeler = get0(app, 'GetModeler')
    modeler._FlagAsMethod('CreateEllipse', 'CreatePlanarSurface2', 'CreateExtrudedBody')
    utility = get0(app, 'GetMathUtility')
    utility._FlagAsMethod('CreateVector')
    settings = derived(gate['design'])['settings']
    n = len(blades)
    arms, records = [], []
    for blade_index in range(n):
        for station in ['lower', 'upper']:
            y = section[f'{station}_station_y_mm']
            heading, centre, radial, tangent = arm_frame(y, settings, section, 360*blade_index/n)
            ellipse = modeler.CreateEllipse(array(centre/1000), section['major_radius_mm']/1000, section['minor_radius_mm']/1000, array(tangent), array([0., -1., 0.]))
            plane = modeler.CreatePlanarSurface2(array(centre/1000), array(radial), array(tangent))
            plane._FlagAsMethod('CreateTrimmedSheet4')
            sheet = plane.CreateTrimmedSheet4(win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, [ellipse]), True)
            blank = modeler.CreateExtrudedBody(sheet, utility.CreateVector(array(radial)), .17)
            if blank is None or get0(blank, 'Check3').Count:
                raise RuntimeError('Invalid arm blank')
            pieces = boolean(blank, central, 15902)
            # The preserved small coaxial bore can leave an inner sliver.
            # Keep only the component extending beyond the hub's 22.5 mm radius.
            def box_radius(body):
                box = body.GetBodyBox()
                return max(np.hypot(x, z) for x in [box[0], box[3]] for z in [box[2], box[5]])*1000
            pieces = [b for b in pieces if box_radius(b) > 30.]
            if len(pieces) != 1:
                raise RuntimeError('Hub trim must leave one outboard arm')
            # Source body order is not an azimuth identifier. Find the blade hit
            # by this arm; require exactly one target before trimming.
            hits = [(i, b) for i, b in enumerate(blades) if boolean(pieces[0], b, 15901)]
            if len(hits) != 1:
                raise RuntimeError(f'Arm must intersect exactly one blade, found {len(hits)}')
            target_index, target = hits[0]
            cut = boolean(pieces[0], target, 15902)
            imported = [add(b, f'TrimCandidate{blade_index}_{station}_{i}') for i, b in enumerate(cut)]
            # Select the part touching the hub; remove any outboard remainder
            # before adding final geometry in a separate fresh part below.
            candidates = [(b, distance(doc, b, hub)) for b in imported]
            touching = [b for b, gap in candidates if gap < 1e-6]
            if len(touching) != 1:
                raise RuntimeError('Expected exactly one hub-connected trim component')
            arm = touching[0]
            blade_gap = distance(doc, arm, target)
            if blade_gap > 1e-6 or boolean(arm, target, 15901) or boolean(arm, hub, 15901):
                raise RuntimeError('Trimmed arm interface check failed')
            union_checks = []
            for other in [hub, target]:
                union = boolean(arm, other, 15903)
                faults = [get0(b, 'Check3').Count for b in union]
                if len(union) != 1 or any(faults):
                    raise RuntimeError('Interface must form one valid temporary union solid')
                union_checks.append({'union_body_count': len(union), 'fault_counts': faults})
            arms.append(get0(arm, 'Copy'))
            records.append({'station': station, 'blade_azimuth_index': blade_index, 'target_body_index': target_index,
                'y_mm': y, 'heading_deg': heading, 'blade_gap_mm': blade_gap,
                'hub_gap_mm': distance(doc, arm, hub), 'cut_component_count': len(cut),
                'conservative_radius_upper_mm': radial_bound(arm, heading),
                'interface_union_checks': union_checks})
            print('ARM', records[-1], flush=True)
    # Discard the diagnostic outboard pieces by creating the deliverable fresh.
    diagnostic_title = get0(doc, 'GetTitle')
    final = app.NewDocument(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\Part.PRTDOT', 0, 0., 0.)
    for i, b in enumerate([central]+blades+arms):
        feature = final.CreateFeatureFromBody3(get0(b, 'Copy'), False, 0)
        if feature is None:
            raise RuntimeError('Final import failed')
        feature.Name = 'ShaftAndHubs' if i == 0 else f'Component{i}'
    rebuilt = bool(final.ForceRebuild3(False))
    solids = final.GetBodies2(0, False)
    faults = [get0(b, 'Check3').Count for b in solids]
    intersections = []
    for i, j in itertools.combinations(range(len(solids)), 2):
        overlap = boolean(solids[i], solids[j], 15901)
        if overlap:
            intersections.append({'indices': [i, j], 'body_count': len(overlap)})
    upper = max(gate['conservative_radius_upper_mm'], radial_bound(central), *(r['conservative_radius_upper_mm'] for r in records))
    passed = rebuilt and len(solids) == 1+3*n and not any(faults) and not intersections and upper <= gate['design']['outer_radius_limit_mm']
    null = win32.VARIANT(pythoncom.VT_DISPATCH, None)
    for ext in ['SLDPRT', 'igs']:
        if not final.Extension.SaveAs(str(out/f'rotor_supported.{ext}'), 0, 1, null, errors, warnings) or errors.value:
            raise RuntimeError('Save failed')
    report = {'accepted_native_contact_and_nonoverlap': passed, 'design': gate['design'],
        'source_rotor_run': rotor_run, 'source_gate_sha256': artifact_sha256(source/'validation.json'),
        'section_sha256': artifact_sha256(section_path), 'body_count': len(solids), 'fault_counts': faults,
        'reference_provenance_sha256': artifact_sha256(provenance_path),
        'rebuild_success': rebuilt, 'arms': records, 'positive_intersections': intersections,
        'conservative_radius_upper_mm': upper,
        'conservative_radial_clearance_mm': gate['design']['outer_radius_limit_mm']-upper,
        'pair_count': len(solids)*(len(solids)-1)//2,
        'scope': 'Native trimmed support experiment with conservative radial enclosure. Zero distance verifies contact but not complete interface coverage or structural bonding. Full original-support reproduction is not claimed. No CFD or physical validation.',
        'sha256': {f'rotor_supported.{ext}': artifact_sha256(out/f'rotor_supported.{ext}') for ext in ['SLDPRT', 'igs']}}
    (out/'validation.json').write_text(json.dumps(report, indent=2))
    app.CloseDoc(diagnostic_title)
    print(json.dumps(report, indent=2))
    if not passed:
        raise RuntimeError('Supported rotor native checks failed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rotor_run')
    parser.add_argument('run')
    args = parser.parse_args()
    build(args.rotor_run, args.run)
