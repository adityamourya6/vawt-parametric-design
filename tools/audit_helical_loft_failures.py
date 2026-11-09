"""Probe alternative native loft recipes on immutable copies of failed inputs."""
import argparse
import itertools
import json
from pathlib import Path
import shutil
import sys

import numpy as np
import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import connector_targets, derived, load_design
from profile_placement import place, curve
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256

MODES = {
    'repeat': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True},
    'reverse': {'reverse': True, 'keep_tangency': True, 'force_nonrational': False, 'guide': True},
    'noTangency': {'reverse': False, 'keep_tangency': False, 'force_nonrational': False, 'guide': True},
    'nonRational': {'reverse': False, 'keep_tangency': True, 'force_nonrational': True, 'guide': True},
    'noGuide': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': False},
    'contour': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'contours': True},
    'topPair': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'subset':['Sketch4','Sketch7']},
    'bottomPair': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'subset':['Sketch7','Sketch9']},
    'topPairNoGuide': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': False, 'subset':['Sketch4','Sketch7']},
    'bottomPairNoGuide': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': False, 'subset':['Sketch7','Sketch9']},
    'seam1': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'seam_segment': 0},
    'seam2': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'seam_segment': 1},
    'seam1NoGuide': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': False, 'seam_segment': 0},
    'seam2NoGuide': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': False, 'seam_segment': 1},
    'influence1': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'influence': 1},
    'influence2': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'influence': 2},
    'surface': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': True, 'surface': True},
    'surfaceNoGuide': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': False, 'surface': True},
    **{f'side{i}': {'reverse': False, 'keep_tangency': True, 'force_nonrational': False, 'guide': False, 'surface': True, 'segment_index': i} for i in range(3)},
}


def probe(app, case, mode, batch):
    source = ROOT/'output/native_loft_reconstruction'/case
    design = load_design(ROOT/f'designs/helical_sweep_20261105/{case}.json')
    config = MODES[mode]
    out = ROOT/'output/helical_failure_audit/20261105'/batch/case/mode
    out.mkdir(parents=True, exist_ok=False)
    path = out/f'{case}_{mode}.SLDPRT'
    source_part = source/('failed_trial.SLDPRT' if (source/'failure.json').exists() else 'reconstructed_blade.SLDPRT')
    shutil.copy2(source_part, path)
    before_hash = artifact_sha256(path)
    assert before_hash == artifact_sha256(source_part)
    errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    doc = app.OpenDoc6(str(path), 1, 1, '', errors, warnings)
    if doc is None or Path(get0(doc, 'GetPathName')).resolve() != path:
        raise RuntimeError('Exact diagnostic copy did not open')
    report = {'case': case, 'mode': mode, 'configuration': config, 'parameters': design['parameters'],
              'source_failed_part_sha256': before_hash, 'input_sha256': artifact_sha256(ROOT/f'designs/helical_sweep_20261105/{case}.json'),
              'scope': 'Diagnostic construction only. Input profiles/guide unchanged; alternative loft options can change intermediate surfaces or smoothness. Not a production candidate acceptance.'}
    try:
        app.ActivateDoc3(str(path), False, 0, errors)
        if Path(get0(app.ActiveDoc, 'GetPathName')).resolve() != path:
            raise RuntimeError('Diagnostic part is not active')
        original_loft = doc.FeatureByName('ReconstructedBlade')
        if original_loft is not None:
            original_loft.Select2(False, 0)
            if not doc.Extension.DeleteSelection2(0):
                raise RuntimeError('Could not remove positive-control loft while retaining inputs')
            if doc.GetBodies2(0, False):
                raise RuntimeError('Positive control retains an old solid')
            report['positive_control_existing_loft_removed'] = True
        doc.ClearSelection2(True)
        settings = derived(design)['settings']
        null = win32.VARIANT(pythoncom.VT_DISPATCH, None)
        profiles = [('Sketch4', 1.), ('Sketch7', .5), ('Sketch9', 0.)]
        if config.get('subset'):
            profiles = [(name,s) for name,s in profiles if name in config['subset']]
        if config['reverse']:
            profiles.reverse()
        for name, s in profiles:
            anchor = place([[0., 0.]], s, settings)[0]/1000
            if 'seam_segment' in config:
                inputs = json.loads((source/'inputs.json').read_text())
                profile = next(p for p in inputs['profiles'] if p['name']==name)
                local = curve(profile['segments'][config['seam_segment']], 2)[-1:]
                anchor = place(local, s, settings)[0]/1000
            if 'segment_index' in config:
                sketch = get0(doc.FeatureByName(f'Profile_{name}'), 'GetSpecificFeature2')
                segments = get0(sketch, 'GetSketchSegments')
                if len(segments) != 3:
                    raise RuntimeError('Expected exactly three native segments')
                data = get0(doc.SelectionManager, 'CreateSelectData')
                data.Mark = 1
                if not segments[config['segment_index']].Select4(True, data):
                    raise RuntimeError('Open segment selection failed')
            elif config.get('contours'):
                sketch = get0(doc.FeatureByName(f'Profile_{name}'), 'GetSpecificFeature2')
                contours = get0(sketch, 'GetSketchContours')
                if len(contours) != 1 or not get0(contours[0], 'IsClosed'):
                    raise RuntimeError('Expected one closed contour')
                data = get0(doc.SelectionManager, 'CreateSelectData')
                data.Mark = 1
                if not contours[0].Select2(True, data):
                    raise RuntimeError('Contour selection failed')
            elif not doc.Extension.SelectByID2(f'Profile_{name}', 'SKETCH', *anchor.tolist(), True, 1, null, 0):
                raise RuntimeError('Profile selection failed')
        if config['guide'] and not doc.Extension.SelectByID2('NonlinearGuide', 'SKETCH', 0., 0., 0., True, 2, null, 0):
            raise RuntimeError('Guide selection failed')
        report['profile_selection_count'] = doc.SelectionManager.GetSelectedObjectCount2(1)
        report['guide_selection_count'] = doc.SelectionManager.GetSelectedObjectCount2(2)
        report['active_path_before_loft'] = get0(app.ActiveDoc, 'GetPathName')
        if Path(report['active_path_before_loft']).resolve() != path:
            raise RuntimeError('Active CAD context changed before loft creation')
        if config.get('surface'):
            doc.InsertLoftRefSurface2(False, config['keep_tangency'], config['force_nonrational'], 1., 0, 0)
            feature = None
            sheets = doc.GetBodies2(1, False) or []
            report['sheet_body_count'] = len(sheets)
            report['sheet_fault_counts'] = [get0(body, 'Check3').Count for body in sheets]
            report['surface_created'] = bool(sheets)
        else:
            feature = doc.FeatureManager.InsertProtrusionBlend2(False, config['keep_tangency'], config['force_nonrational'], 1., 0, 0, 1., 1., True, True, False, 0., 0., 0, False, False, True, config.get('influence', 0))
        report['feature_created'] = None if config.get('surface') else feature is not None
        if feature is not None:
            feature.Name = 'DiagnosticLoft'
            report['feature_error_code'] = get0(feature, 'GetErrorCode')
            report['rebuild_success'] = bool(doc.ForceRebuild3(False))
            bodies = doc.GetBodies2(0, False) or []
            report['solid_body_count'] = len(bodies)
            report['fault_counts'] = [get0(body, 'Check3').Count for body in bodies]
            picks = get0(feature, 'GetDefinition').PickPoints
            observed = [np.array([get0(win32.Dispatch(p), 'ArrayData') for p in chain])*1000 for chain in picks]
            chains = json.loads((ROOT/'reports/helical_baseline/native_anomaly_summary.json').read_text())['native_loft_connectors']
            expected = [np.array(connector_targets(c, settings, design['parameters']['chord_scale'], design['parameters']['thickness_ratio_multiplier'])) for c in chains]
            if config['reverse']:
                expected = [a[::-1] for a in expected]
            if len(observed) == len(expected) and all(a.shape == (3,3) for a in observed):
                cost = [[float(np.linalg.norm(a-b, axis=1).max()) for b in expected] for a in observed]
                error = min(max(cost[i][p[i]] for i in range(3)) for p in itertools.permutations(range(3)))
                report['connector_landmark_max_error_mm'] = error
            report['valid_single_native_solid'] = bool(report['rebuild_success'] and len(bodies)==1 and report['fault_counts']==[0])
        else:
            report['solid_body_count'] = len(doc.GetBodies2(0, False) or [])
            report['valid_single_native_solid'] = False
            report['native_error_limit'] = ('Surface API returns void; use sheet_body_count and sheet_fault_counts for its result.' if config.get('surface') else 'No feature handle returned. GetCreateFeatureErrors is documented only for Mate Controller creation, so it is not used as a loft error code.')
        doc.ClearSelection2(True)
        if not doc.Extension.SaveAs(str(path), 0, 1, null, errors, warnings) or errors.value:
            raise RuntimeError('Diagnostic native save failed')
        if report['valid_single_native_solid']:
            if not doc.Extension.SaveAs(str(out/'diagnostic.igs'), 0, 1, null, errors, warnings) or errors.value:
                raise RuntimeError('Diagnostic IGES export failed')
        report['sha256'] = {path.name: artifact_sha256(path)}
        if (out/'diagnostic.igs').exists():
            report['sha256']['diagnostic.igs'] = artifact_sha256(out/'diagnostic.igs')
    except Exception as exc:
        report['probe_error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        (out/'probe.json').write_text(json.dumps(report, indent=2))
        app.CloseDoc(str(path))
    assert artifact_sha256(source_part) == before_hash
    print(case, mode, 'feature', report.get('feature_created'), 'surface', report.get('surface_created'), 'valid solid', report.get('valid_single_native_solid'), 'error', report.get('probe_error'), flush=True)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', nargs='+', default=[f'doe1105c{i:02}' for i in [3,4,5,6]])
    parser.add_argument('--modes', nargs='+', choices=list(MODES), default=list(MODES))
    parser.add_argument('--batch', default='serial')
    args = parser.parse_args()
    if not args.batch.isalnum() or not set(args.cases) <= {f'doe1105c{i:02}' for i in [1,2,3,4,5,6,10]}:
        parser.error('Use a new alphanumeric batch and frozen failure/positive-control cases')
    app = win32.Dispatch('SldWorks.Application')
    old_mode = bool(app.CommandInProgress)
    try:
        app.CommandInProgress = True
        for case in args.cases:
            for mode in args.modes:
                probe(app, case, mode, args.batch)
    finally:
        app.CommandInProgress = old_mode
