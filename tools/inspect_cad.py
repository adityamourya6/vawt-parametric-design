"""Inspect actual SolidWorks blade bodies and sketch geometry without editing."""
from pathlib import Path
import argparse
import json
import pythoncom
import win32com.client as win32


def get0(obj, name):
    value = getattr(obj, name)
    return value() if callable(value) and not hasattr(value, "_oleobj_") else value


def inspect(app, path):
    errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    model = app.OpenDoc6(str(path.resolve()), 1, 3, "", errors, warnings)
    if model is None:
        raise RuntimeError(f"Cannot open {path}: {errors.value}")
    result = {"file": str(path.resolve()), "bodies": [], "sketches": []}
    for body in model.GetBodies2(0, False) or []:
        props = body.GetMassProperties(1.0)
        result["bodies"].append({"name": body.Name, "mass_properties": list(props),
                                  "face_count": len(get0(body, "GetFaces") or []),
                                  "box": list(get0(body, "GetBodyBox"))})
    for index in range(1, 9):
        feature = model.FeatureByName(f"Sketch{index}")
        if feature is None:
            continue
        sketch = get0(feature, "GetSpecificFeature2")
        segments = []
        for seg in get0(sketch, "GetSketchSegments") or []:
            record = {"type": get0(seg, "GetType")}
            if record["type"] == 0:
                start = get0(seg, "GetStartPoint2")
                end = get0(seg, "GetEndPoint2")
                record["samples"] = [[p.X, p.Y, p.Z] for p in (start, end)]
                segments.append(record)
                continue
            curve = get0(seg, "GetCurve")
            lower = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.0)
            upper = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.0)
            closed = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            periodic = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
            curve.GetEndParams(lower, upper, closed, periodic)
            lo, hi = lower.value, upper.value
            record["samples"] = [list(curve.Evaluate2(lo + (hi-lo)*j/2000, 0))[:3] for j in range(2001)]
            segments.append(record)
        result["sketches"].append({"name": feature.Name, "segments": segments})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("part", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    app = win32.DispatchEx("SldWorks.Application")
    data = inspect(app, args.part)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps({"bodies": data["bodies"], "sketches": [{"name": s["name"], "segment_count": len(s["segments"])} for s in data["sketches"]]}, indent=2))
