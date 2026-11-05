"""Controlled identity experiment: select the spline as a reference-curve feature."""
import pythoncom
import win32com.client as win32

import run_native_loft as runner
from native_twist_guide import get0, interpolated_guide


def reference_guide(doc, manager, settings):
    _, name, _, construction = interpolated_guide(doc, manager, settings)
    doc.ClearSelection2(True)
    null = win32.VARIANT(pythoncom.VT_DISPATCH, None)
    if not doc.Extension.SelectByID2(name, 'SKETCH', 0., 0., 0., False, 1, null, 0):
        raise RuntimeError('Reference-curve source selection failed')
    if not get0(doc, 'InsertCompositeCurve'):
        raise RuntimeError('Reference-curve insertion failed')
    feature = doc.FeatureByPositionReverse(0)
    feature.Name = 'GuideReference'
    owner = get0(feature, 'GetSpecificFeature2')
    edges = get0(owner, 'GetSegments')
    curve = get0(edges[0], 'GetCurve')
    # Keep source owners alive for the complete native experiment.
    reference_guide.owners = (feature, owner, edges)
    construction['reference_curve_wrapper'] = True
    return curve, 'GuideReference', 'REFERENCECURVES', construction


if __name__ == '__main__':
    runner.interpolated_guide = reference_guide
    runner.build_profiles(win32.GetActiveObject('SldWorks.Application'), 'twist06refidentity', True, force_spline_guide=True)
