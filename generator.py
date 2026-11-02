"""Build straight NACA 00XX blade solids in a native SolidWorks part."""

from __future__ import annotations

import argparse
import json
import math
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REQUIRED = {
    "design_id", "rotor_diameter_mm", "blade_height_mm", "blade_count",
    "blade_chord_mm", "airfoil_family", "blade_thickness_ratio",
    "trailing_edge_thickness_mm", "blade_pitch_deg",
    "pitch_axis_chord_fraction", "blade_azimuth_offset_deg",
    "airfoil_points_per_surface", "model_scope",
}


def load_design(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    missing = REQUIRED - data.keys()
    if missing:
        raise ValueError(f"Missing parameters: {', '.join(sorted(missing))}")
    if data["model_scope"] != "blades_only":
        raise ValueError("Only model_scope='blades_only' is implemented")
    if data["airfoil_family"] != "NACA_00XX":
        raise ValueError("Only symmetric NACA_00XX sections are implemented")
    if not str(data["design_id"]).replace("_", "").replace("-", "").isalnum():
        raise ValueError("design_id must contain only letters, digits, '_' or '-'")
    for key in ("rotor_diameter_mm", "blade_height_mm", "blade_chord_mm"):
        if not 0 < float(data[key]) < 100000:
            raise ValueError(f"{key} must be positive and finite")
    if type(data["blade_count"]) is not int or not 2 <= data["blade_count"] <= 8:
        raise ValueError("blade_count must be an integer from 2 to 8")
    if not 0.06 <= float(data["blade_thickness_ratio"]) <= 0.4:
        raise ValueError("blade_thickness_ratio must be between 0.06 and 0.4")
    if not 0 <= float(data["trailing_edge_thickness_mm"]) < 0.02 * float(data["blade_chord_mm"]):
        raise ValueError("trailing edge must be less than 2% of chord")
    if not 0 <= float(data["pitch_axis_chord_fraction"]) <= 1:
        raise ValueError("pitch_axis_chord_fraction must be in [0, 1]")
    if type(data["airfoil_points_per_surface"]) is not int or not 20 <= data["airfoil_points_per_surface"] <= 300:
        raise ValueError("airfoil_points_per_surface must be 20..300")
    if float(data["blade_chord_mm"]) >= 0.5 * float(data["rotor_diameter_mm"]):
        raise ValueError("blade chord is too large relative to rotor diameter")
    for key in ("blade_pitch_deg", "blade_azimuth_offset_deg"):
        if not math.isfinite(float(data[key])):
            raise ValueError(f"{key} must be finite")
    tolerance = float(data.get("profile_tolerance_mm", 0.005))
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("profile_tolerance_mm must be positive and finite")
    return data


def section_points(design: dict, blade_index: int) -> list[tuple[float, float]]:
    """Airfoil interpolation points in sketch coordinates (metres).

    Ordered upper trailing edge -> nose -> lower trailing edge. The nose is
    internal to one spline, avoiding a join between two curves there.
    """
    n = int(design["airfoil_points_per_surface"])
    c = float(design["blade_chord_mm"]) / 1000.0
    t = float(design["blade_thickness_ratio"])
    te = float(design["trailing_edge_thickness_mm"]) / 1000.0
    r = float(design["rotor_diameter_mm"]) / 2000.0
    mount = float(design["pitch_axis_chord_fraction"])
    az = math.radians(float(design["blade_azimuth_offset_deg"]) + blade_index * 360.0 / int(design["blade_count"]))
    pitch = math.radians(float(design["blade_pitch_deg"]))
    radial = (math.cos(az), math.sin(az))
    tangent = (-math.sin(az), math.cos(az))
    chord_dir = (math.cos(pitch) * tangent[0] + math.sin(pitch) * radial[0],
                 math.cos(pitch) * tangent[1] + math.sin(pitch) * radial[1])
    normal_dir = (-math.sin(pitch) * tangent[0] + math.cos(pitch) * radial[0],
                  -math.sin(pitch) * tangent[1] + math.cos(pitch) * radial[1])
    # Set the last NACA thickness coefficient so the specified blunt TE is exact.
    last_coefficient = 0.1036 - te / (10.0 * t * c)

    def point(i: int, sign: int) -> tuple[float, float]:
        x = 0.5 * (1.0 - math.cos(math.pi * i / n))
        half_thickness = 5.0 * t * c * (0.2969 * math.sqrt(x) - 0.1260 * x
            - 0.3516 * x**2 + 0.2843 * x**3 - last_coefficient * x**4)
        along = (x - mount) * c
        across = sign * half_thickness
        return (r * radial[0] + along * chord_dir[0] + across * normal_dir[0],
                r * radial[1] + along * chord_dir[1] + across * normal_dir[1])

    # Upper TE -> LE -> lower TE -> flat TE closure.
    return [point(i, 1) for i in range(n, -1, -1)] + [point(i, -1) for i in range(1, n + 1)]


def find_template() -> Path:
    matches = sorted(Path(r"C:\ProgramData\SOLIDWORKS").glob("SOLIDWORKS */templates/Part.PRTDOT"))
    if not matches:
        raise FileNotFoundError("No SolidWorks Part.PRTDOT found; set up a default part template")
    return matches[-1]


def com_noargs(obj, name):
    """Handle pywin32 exposing a no-argument API as a method or property."""
    value = getattr(obj, name)
    return value() if callable(value) and not hasattr(value, "_oleobj_") else value


def verify_spline(segment, design: dict, blade_index: int) -> dict:
    """Measure the actual CAD curve against the requested analytic section."""
    import pythoncom
    from win32com.client import VARIANT

    curve = com_noargs(segment, "GetCurve")
    lower = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.0)
    upper = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_R8, 0.0)
    closed = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
    periodic = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
    if not curve.GetEndParams(lower, upper, closed, periodic):
        raise RuntimeError("Could not measure the generated spline")
    c = float(design["blade_chord_mm"])
    t = float(design["blade_thickness_ratio"])
    te = float(design["trailing_edge_thickness_mm"])
    k = 0.1036 - te/(10*t*c)
    az = math.radians(design["blade_azimuth_offset_deg"] + blade_index*360/design["blade_count"])
    pitch = math.radians(design["blade_pitch_deg"])
    radial = (math.cos(az), math.sin(az))
    tangent = (-math.sin(az), math.cos(az))
    chord = tuple(math.cos(pitch)*q + math.sin(pitch)*r for q,r in zip(tangent, radial))
    normal = tuple(-math.sin(pitch)*q + math.cos(pitch)*r for q,r in zip(tangent, radial))
    max_error = 0.0
    sample_count = 1001
    for i in range(sample_count):
        u = lower.value + (upper.value-lower.value)*i/(sample_count-1)
        point = curve.Evaluate2(u, 0)
        offset = tuple(point[j]*1000 - design["rotor_diameter_mm"]/2*radial[j] for j in range(2))
        x = sum(q*r for q,r in zip(offset, chord)) + design["pitch_axis_chord_fraction"]*c
        y = sum(q*r for q,r in zip(offset, normal))
        xn = min(1.0, max(0.0, x/c))
        expected_y = 5*t*c*(0.2969*math.sqrt(xn)-0.1260*xn-0.3516*xn**2+0.2843*xn**3-k*xn**4)
        max_error = max(max_error, abs(abs(y)-expected_y), max(0.0, -x, x-c))
    tolerance = float(design.get("profile_tolerance_mm", 0.005))
    if max_error > tolerance:
        raise RuntimeError(f"Blade {blade_index+1} curve error {max_error:.6g} mm exceeds {tolerance} mm; increase airfoil_points_per_surface")
    return {"blade": blade_index+1, "sample_count": sample_count,
            "max_sampled_ordinate_error_mm": max_error, "tolerance_mm": tolerance}


def verify_bodies(model, design: dict) -> list[dict]:
    import pythoncom
    from win32com.client import VARIANT
    bodies = model.GetBodies2(0, False) or []  # 0 = solid bodies
    if len(bodies) != design["blade_count"]:
        raise RuntimeError("Generated solid-body count does not match blade_count")
    c = design["blade_chord_mm"]/1000
    t = design["blade_thickness_ratio"]
    te = design["trailing_edge_thickness_mm"]/1000
    k = 0.1036-te/(10*t*c)
    area = 10*t*c*c*(0.2969*2/3-0.1260/2-0.3516/3+0.2843/4-k/5)
    expected_volume = area*design["blade_height_mm"]/1000
    result = []
    for body in bodies:
        mass = com_noargs(model.Extension, "CreateMassProperty2")
        mass.UseSystemUnits = True
        mass.AccuracyLevel = 2
        mass.SelectedItems = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, (body,))
        com_noargs(mass, "Recalculate")
        volume = mass.Volume
        relative_error = abs(volume/expected_volume-1)
        # Allows kernel integration tolerances while catching incorrect shapes.
        if relative_error > 1e-4:
            raise RuntimeError(f"{body.Name}: volume differs from analytic blade by {relative_error:.3%}")
        result.append({"name": body.Name, "volume_m3": volume,
                       "expected_volume_m3": expected_volume,
                       "relative_volume_error": relative_error,
                       "face_count": len(com_noargs(body, "GetFaces") or [])})
    return result


def build(design: dict, source: Path, output_root: Path = ROOT / "output", file_suffix: str = "") -> Path:
    import pythoncom
    import win32com.client  # only needed for a real CAD build

    output = output_root.resolve() / design["design_id"]
    output.mkdir(parents=True, exist_ok=True)
    if file_suffix and not file_suffix.replace("_", "").replace("-", "").isalnum():
        raise ValueError("file_suffix must contain only letters, digits, '_' or '-'")
    file_stem = design["design_id"] + file_suffix
    template = find_template()
    app = win32com.client.Dispatch("SldWorks.Application")
    model = app.NewDocument(str(template), 0, 0, 0)
    if model is None:
        raise RuntimeError(f"SolidWorks could not create a part from {template}")

    height = float(design["blade_height_mm"]) / 1000.0
    no_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    profile_checks = []
    try:
        for blade_index in range(int(design["blade_count"])):
            model.ClearSelection2(True)
            if not model.Extension.SelectByID2("Top Plane", "PLANE", 0, 0, 0, False, 0, no_callout, 0):
                raise RuntimeError("Could not select Top Plane; check SolidWorks document language")
            sketch = model.SketchManager
            sketch.InsertSketch(True)
            model.ClearSelection2(True)
            points = section_points(design, blade_index)
            previous_add_to_db = sketch.AddToDB
            sketch.AddToDB = True
            try:
                # Explicit double SAFEARRAY; a Python tuple alone becomes a
                # VARIANT array and is rejected by some SolidWorks versions.
                coordinates = win32com.client.VARIANT(
                    pythoncom.VT_ARRAY | pythoncom.VT_R8,
                    [v for x, y in points for v in (x, y, 0.0)],
                )
                spline = sketch.CreateSpline2(coordinates, True)
                if spline is None:
                    raise RuntimeError(f"Failed drawing blade {blade_index + 1} spline")
                profile_checks.append(verify_spline(spline, design, blade_index))
                # AddToDB bypasses snapping/automatic relations for the short
                # closing edge, preserving the exact requested coordinates.
                a, b = points[-1], points[0]
                if math.dist(a, b) > 1e-10:
                    if sketch.CreateLine(a[0], a[1], 0, b[0], b[1], 0) is None:
                        raise RuntimeError(f"Failed closing blade {blade_index + 1} trailing edge")
            finally:
                sketch.AddToDB = previous_add_to_db
            sketch.InsertSketch(True)
            model.ClearSelection2(True)
            if not model.Extension.SelectByID2(
                f"Sketch{blade_index + 1}", "SKETCH", 0, 0, 0, False, 0, no_callout, 0
            ):
                raise RuntimeError(f"Could not select blade {blade_index + 1} sketch")
            # SolidWorks API length units are metres. MergeResult=False retains
            # separate blade bodies until physical struts are implemented.
            feature = model.FeatureManager.FeatureExtrusion3(
                True, False, False, 0, 0, height, 0.001,
                False, False, False, False, 0, 0,
                False, False, False, False, False, True, True, 0, 0, False)
            if feature is None:
                raise RuntimeError(f"SolidWorks could not extrude blade {blade_index + 1}")
            feature.Name = f"Blade_{blade_index + 1:02d}"

        if not model.ForceRebuild3(False):
            raise RuntimeError("SolidWorks reported a rebuild failure")
        body_checks = verify_bodies(model, design)
        model.ClearSelection2(True)
        part_path = output / f"{file_stem}.SLDPRT"
        step_path = output / f"{file_stem}.STEP"
        # SaveAs error and warning parameters are COM output values. Check both
        # API return and resulting file because COM wrappers vary by version.
        export_data = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
        errors = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        warnings = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        saved = model.Extension.SaveAs(str(part_path), 0, 1, export_data, errors, warnings)
        if not saved:
            raise RuntimeError(f"SolidWorks native save failed: errors={errors.value}, warnings={warnings.value}")
        if not part_path.is_file():
            raise RuntimeError("SolidWorks did not save the native part")
        model.ClearSelection2(True)
        errors = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        warnings = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        saved = model.Extension.SaveAs(str(step_path), 0, 1, export_data, errors, warnings)
        if not saved:
            raise RuntimeError(f"SolidWorks STEP export failed: errors={errors.value}, warnings={warnings.value}")
        if not step_path.is_file():
            raise RuntimeError("SolidWorks did not export STEP")
        shutil.copy2(source, output / "design.json")
        (output / "geometry_checks.json").write_text(json.dumps({
            "profile_representation": "single spline with flat trailing-edge closure",
            "profile_checks": profile_checks, "body_checks": body_checks,
        }, indent=2), encoding="utf-8")
        return output
    finally:
        # Leave the document open on failure for inspection. On success the
        # caller may inspect it in SolidWorks as well.
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "build"))
    parser.add_argument("design", type=Path)
    parser.add_argument("--output-root", type=Path, default=ROOT / "output")
    parser.add_argument("--file-suffix", default="", help="Optional suffix to avoid clashes with open parts")
    args = parser.parse_args()
    design = load_design(args.design)
    print(f"Valid design: {design['design_id']} ({design['blade_count']} blades)")
    if args.command == "build":
        print(f"Built: {build(design, args.design, args.output_root, args.file_suffix)}")


if __name__ == "__main__":
    main()
