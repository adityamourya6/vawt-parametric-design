"""Check whether frozen sketch profiles can independently form native solids."""
import json
from pathlib import Path
import shutil
import sys

import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256


def main():
    app = win32.GetActiveObject('SldWorks.Application')
    previous = bool(app.CommandInProgress)
    records = []
    try:
        app.CommandInProgress = True
        for n in [1,3,4,5,6]:
            case = f'doe1105c{n:02}'
            source = ROOT/'output/native_loft_reconstruction'/case
            source_part = source/('failed_trial.SLDPRT' if (source/'failure.json').exists() else 'reconstructed_blade.SLDPRT')
            folder = ROOT/'output/helical_failure_audit/20261105/extrusions'/case
            folder.mkdir(parents=True, exist_ok=False)
            target = folder/f'{case}_extrusions.SLDPRT'
            shutil.copy2(source_part, target)
            source_hash = artifact_sha256(source_part)
            errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            doc = app.OpenDoc6(str(target), 1, 1, '', errors, warnings)
            app.ActivateDoc3(str(target), False, 0, errors)
            assert Path(get0(app.ActiveDoc, 'GetPathName')).resolve() == target
            old = doc.FeatureByName('ReconstructedBlade')
            if old is not None:
                old.Select2(False, 0)
                assert doc.Extension.DeleteSelection2(0)
            assert not doc.GetBodies2(0, False)
            report = {'case': case, 'source_sha256': source_hash, 'profiles': [],
                      'scope': 'Independent 3 mm profile extrusions test native input-region validity only, not a rotor or guided loft.'}
            for name in ['Sketch4','Sketch7','Sketch9']:
                feature = doc.FeatureByName('Profile_'+name)
                sketch = get0(feature, 'GetSpecificFeature2')
                contours = get0(sketch, 'GetSketchContours') or []
                row = {'profile': name, 'contour_count': len(contours),
                       'closed': [bool(get0(c, 'IsClosed')) for c in contours]}
                doc.ClearSelection2(True)
                assert feature.Select2(False, 0)
                created = doc.FeatureManager.FeatureExtrusion2(True, False, False, 0, 0, .003, .003,
                    False, False, False, False, 0., 0., False, False, False, False, False, False, True, 0, 0., False)
                row['feature_created'] = created is not None
                if created is not None:
                    created.Name = 'Extrusion_'+name
                report['profiles'].append(row)
            report['rebuild_success'] = bool(doc.ForceRebuild3(False))
            bodies = doc.GetBodies2(0, False) or []
            report['solid_body_count'] = len(bodies)
            report['fault_counts'] = [get0(b, 'Check3').Count for b in bodies]
            doc.ClearSelection2(True)
            assert doc.Extension.SaveAs(str(target), 0, 1, win32.VARIANT(pythoncom.VT_DISPATCH, None), errors, warnings) and errors.value == 0
            report['sha256'] = {target.name: artifact_sha256(target)}
            (folder/'extrusions.json').write_text(json.dumps(report, indent=2))
            records.append(report)
            app.CloseDoc(str(target))
            assert artifact_sha256(source_part) == source_hash
            print(case, report['solid_body_count'], report['fault_counts'], flush=True)
    finally:
        app.CommandInProgress = previous
    (ROOT/'output/helical_failure_audit/20261105/extrusions/summary.json').write_text(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
