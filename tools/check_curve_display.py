"""Check saved spline curvature and the document's display tessellation."""
import json
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pythoncom
import win32com.client as win32
from generator import com_noargs

root = Path(__file__).resolve().parents[1]
path = root / "output/corrected/castelli_baseline/castelli_baseline_smooth.SLDPRT"
app = win32.Dispatch("SldWorks.Application")
model = app.GetOpenDocumentByName(str(path))
if model is None:
    errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    model = app.OpenDoc6(str(path), 1, 3, "", errors, warnings)
if model is None:
    raise RuntimeError("Could not open the saved smooth baseline")
ext = model.Extension
report = {"file": str(path), "display": {
    "shaded_mode": ext.GetUserPreferenceInteger(44, 0),
    "shaded_deviation_mm": ext.GetUserPreferenceDouble(32, 0)*1000,
    "wireframe_mode": ext.GetUserPreferenceInteger(45, 0),
    "wireframe_quality": ext.GetUserPreferenceInteger(46, 0),
    "optimize_edge_length": ext.GetUserPreferenceToggle(210, 0),
}, "curves": []}
for blade in range(1, 4):
    sketch = com_noargs(model.FeatureByName(f"Sketch{blade}"), "GetSpecificFeature2")
    spline = next(s for s in com_noargs(sketch, "GetSketchSegments") if com_noargs(s, "GetType") == 3)
    curve = com_noargs(spline, "GetCurve")
    lo = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.0)
    hi = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.0)
    closed = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
    periodic = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
    curve.GetEndParams(lo, hi, closed, periodic)
    curvatures = []
    speeds = []
    points = []
    for i in range(2001):
        values = curve.Evaluate2(lo.value + (hi.value-lo.value)*i/2000, 2)
        x,y,z,dx,dy,dz,ddx,ddy,ddz = values[:9]
        speed = math.hypot(dx,dy)
        speeds.append(speed)
        curvatures.append((dx*ddy-dy*ddx)/(speed**3))
        points.append((x,y,z))
    flips = sum(a*b < 0 for a,b in zip(curvatures,curvatures[1:]))
    report["curves"].append({"blade": blade, "sample_count": len(curvatures),
                             "curvature_sign_changes": flips,
                             "min_curvature_per_m": min(curvatures),
                             "max_curvature_per_m": max(curvatures),
                             "min_parameter_speed": min(speeds)})
(root/"reports/curve_display_check.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
