"""Account for slow force drift using saved wall fields from matched E387 runs."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from aero.e387_boundary_mesh import read_su2, boundary_loop
from aero.e387_nearwall_audit import boundary_geometry, coefficients
from aero.e387_scalar_step_comparison import force_components
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options
from aero.su2_wall_probe import read_surface

CONTROL = Path("output/e387_fresh_convergence/20261118/continuous301")
PATCH = Path("output/e387_fan_gradation/20261119/fixed_exterior")
INDICES = (50, 100, 150, 200, 250, 300)


def account(x, pressure, shear, total):
    bins = np.digitize(x, [.1, .7, .95])
    signed = np.bincount(bins, weights=pressure, minlength=4)
    absolute = np.bincount(bins, weights=abs(pressure), minlength=4)
    p, s = float(pressure.sum()), float(shear.sum())
    return {"total_delta_cd": total, "pressure_delta_cd": p, "tangential_delta_cd": s,
            "unresolved_remainder_delta_cd": total-p-s, "pressure_signed_by_bin": signed.tolist(),
            "absolute_pressure_change_by_bin": absolute.tolist()}


def measure(folder, mesh_path, states, expected_history=None):
    cfg = options(folder/"case.cfg")
    pts, _, markers = read_su2(mesh_path)
    wall = boundary_loop(pts, markers["Airfoil"])
    normals, weights, _ = boundary_geometry(wall)
    alpha = np.deg2rad(float(cfg["AOA"]))
    flow = np.array([np.cos(alpha), np.sin(alpha)])
    origin = [float(cfg["REF_ORIGIN_MOMENT_X"]), float(cfg["REF_ORIGIN_MOMENT_Y"])]
    ref, length = float(cfg["REF_AREA"]), float(cfg["REF_LENGTH"])
    rows = read_history(folder/"history.csv")
    if expected_history and binary_hash(folder/"history.csv") != expected_history:
        raise ValueError("Control history changed")
    if [row["Inner_Iter"] for row in rows] != list(range(301)):
        raise ValueError("Expected continuous 301-update run")
    meta = json.loads((folder/"run.json").read_text())
    paths = [folder/name for name in ("case.cfg", "history.csv", "run.json", "forces_breakdown.dat")]
    mesh_hash = (binary_hash(mesh_path) if mesh_path.exists() else
                 hashlib.sha256(gzip.decompress(Path(str(mesh_path)+".gz").read_bytes())).hexdigest())
    if mesh_hash != meta["input_sha256"]["mesh.su2"] or binary_hash(paths[0]) != meta["input_sha256"]["case.cfg"]:
        raise ValueError("Run inputs differ from archived identities")
    series = {}
    for i in INDICES:
        file = folder/f"surface_flow_{i:06d}.vtk"
        if binary_hash(file) != states[i]["wall_sha256"]:
            raise ValueError(f"Wall snapshot {i} changed")
        paths.append(file)
        xy, f = read_surface(file)
        d, ix = cKDTree(xy[:, :2]).query(wall)
        if len(xy) != len(wall) or len(np.unique(ix)) != len(wall) or d.max() > 1e-6:
            raise ValueError("Wall correspondence failed")
        pressure = -normals*f["Pressure_Coefficient"][ix, None]/ref
        shear = f["Skin_Friction_Coefficient"][ix, :2]*weights[:, None]/ref
        series[i] = pressure @ flow, shear @ flow
    integrated = coefficients(wall, pressure, alpha, origin, length)
    printed = force_components(folder/"forces_breakdown.dat")
    pressure_error = max(abs(integrated[k]-printed[k]["pressure"]) for k in printed)
    total_error = max(abs(rows[-1][k]-printed[k]["total"]) for k in printed)
    if max(pressure_error, total_error) > 1e-6:
        raise ValueError("Reintegrated endpoint disagrees with printed forces")
    intervals = {}
    for i, j in [*zip(INDICES, INDICES[1:]), (200, 300), (50, 300)]:
        a, b = series[i], series[j]
        intervals[f"{i+1}-{j+1}"] = account(wall[:, 0], b[0]-a[0], b[1]-a[1], rows[j]["CD"]-rows[i]["CD"])
    return {"inputs_sha256": {str(p):binary_hash(p) for p in paths}, "mesh_sha256":meta["input_sha256"]["mesh.su2"],
            "endpoint_pressure_max_error":pressure_error,"endpoint_total_max_error":total_error,"intervals":intervals}


def audit(root):
    original = json.loads((CONTROL/"analysis.json").read_text())
    revised = json.loads((PATCH/"continuous301/comparison.json").read_text())
    if not original["limited_numerical_checks_passed"] or not all(revised["checks"].values()):
        raise ValueError("Source run integrity checks failed")
    states = {s["local_inner_iter"]: s for s in original["snapshots"]}
    expected = json.loads((PATCH/"continuous_protocol.json").read_text())["control_hashes"]["run/history.csv"]
    result = {"original":measure(CONTROL/"run", CONTROL/"run/mesh.su2", states, expected),
              "fixed_exterior":measure(PATCH/"continuous301", PATCH/"mesh.su2",
                                       {int(i):s for i,s in revised["states"].items()})}
    root.mkdir(parents=True,exist_ok=False)
    (root/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    lines = ["# Which forces account for the slow E387 drag drift?", "",
             "Endpoint differences use the same physical wall nodes on both meshes. Updates 201 and 301 bracket "
             "100 updates. This endpoint difference and the relative span of the final 100 history records are distinct quantities.", "",
             "| Mesh and updates | Total drag change | Pressure | Tangential skin friction | Remainder |",
             "|---|---:|---:|---:|---:|"]
    for label, data in result.items():
        for period in ("51-301","201-301"):
            a = data["intervals"][period]
            lines.append(f"| {label}, {period} | {a['total_delta_cd']:.8f} | {a['pressure_delta_cd']:.8f} | "
                         f"{a['tangential_delta_cd']:.8f} | {a['unresolved_remainder_delta_cd']:.8f} |")
    lines += ["", "From updates 201 to 301 the signed wall-shear share of the drag change was " +
              " and ".join(f"{100*d['intervals']['201-301']['tangential_delta_cd']/d['intervals']['201-301']['total_delta_cd']:.2f}% ({name})"
                           for name,d in result.items()) + "."]
    lines += ["", "Original mesh, updates 201 through 301", "",
              "| Chord range | Signed pressure drag change | Share of absolute nodal change |","|---|---:|---:|"]
    a = result["original"]["intervals"]["201-301"]
    absolute = np.asarray(a["absolute_pressure_change_by_bin"])
    for label, signed, frac in zip(["x/c < 0.1","0.1 to <0.7","0.7 to <0.95","x/c >= 0.95"],
                                    a["pressure_signed_by_bin"],absolute/absolute.sum()):
        lines.append(f"| {label} | {signed:.8f} | {100*frac:.2f}% |")
    lines += ["", "The remainder includes traction components and export precision or staging differences. "
              "All twelve snapshots were checked against their archived identities. Pressure and total endpoint "
              "coefficients were checked against the printed lift, drag and moment to 1e-6 absolute. "
              "These diagnostics describe numerical evolution. They provide no validated aerodynamic coefficients."]
    (root/"REPORT.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    audit(parser.parse_args().root)
