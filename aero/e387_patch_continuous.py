"""Matched continuous freestream run on the E387 triangle patch."""
import argparse
import gzip
import json
from pathlib import Path
import tempfile
import time

from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE


def inputs(root):
    spec = json.loads((root / "continuous_protocol.json").read_text())
    control = Path(spec["control"])
    hashes = {control / n: sha for n, sha in spec["control_hashes"].items()}
    hashes.update({root / "startup3/startup_result.json": spec["startup_sha256"],
                   root / "startup3/history.csv": spec["startup_history_sha256"],
                   root / "mesh.su2.gz": spec["mesh_gzip_sha256"],
                   root / "analysis.json": spec["geometry_sha256"], EXECUTABLE: spec["executable_sha256"]})
    if not all(binary_hash(p) == digest for p, digest in hashes.items()):
        raise ValueError("Registered inputs changed")
    if not json.loads((root / "startup3/startup_result.json").read_text())["startup_feasible"]:
        raise ValueError("Candidate did not pass startup")
    return spec, control


def run_case(root):
    spec, control = inputs(root)
    dest = root / "continuous301"
    with tempfile.TemporaryDirectory() as temp:
        mesh = Path(temp) / "mesh.su2"
        mesh.write_bytes(gzip.decompress((root / "mesh.su2.gz").read_bytes()))
        if binary_hash(mesh) != spec["mesh_raw_sha256"]:
            raise ValueError("Mesh identity mismatch")
        start = time.monotonic()
        run(EXECUTABLE, control / "run/case.cfg", mesh, dest, iterations=spec["updates"],
            timeout_s=spec["timeout_s"], threads=1, history_fields=HISTORY, stop_condition=history_guard)
        (dest / "timing.json").write_text(json.dumps({"wall_seconds": time.monotonic()-start}) + "\n")
    analyze(root)


def analyze(root):
    spec, control = inputs(root)
    dest = root / "continuous301"
    batch = json.loads((dest / "run.json").read_text())
    rows = read_history(dest / "history.csv") if batch["history_rows"] else []
    base = read_history(control / "run/history.csv")
    count = json.loads((root / "analysis.json").read_text())["quality"]["nodes"]
    states, errors = {}, []
    for path in sorted(dest.glob("restart_flow_*.dat")):
        index = int(path.stem.rsplit("_", 1)[1])
        try:
            states[index] = snapshot(dest, index, 0, count)
        except (ValueError, OSError, KeyError) as exc:
            errors.append(str(exc))
    misses = {key: sum(r[key] > -6 for r in rows) for key in ["LinSolRes", "LinSolResTurb", "LinSolResTrans"]}
    final = states.get(300)
    checks = {
        "batch_success": batch["status"] == "batch_completed",
        "consecutive_301": [r["Inner_Iter"] for r in rows] == list(range(301)),
        "fixed_cfl20": bool(rows) and all(r["Min CFL"] == r["Max CFL"] == 20 for r in rows),
        "exact_candidate_startup_prefix": rows[:3] == read_history(root / "startup3/history.csv"),
        "identical_config": binary_hash(dest / "case.cfg") == spec["control_hashes"]["run/case.cfg"],
        "candidate_mesh": batch["input_sha256"]["mesh.su2"] == spec["mesh_raw_sha256"],
        "freestream": batch["restart"] is None and not (dest / "restart_input.dat").exists(),
        "all_linear_targets": bool(rows) and not any(misses.values()),
        "valid_snapshots": not errors and sorted(states) == [50, 100, 150, 200, 250, 300]
                           and all(all(s["state_sign_checks"].values()) for s in states.values()),
        "endpoint_copies_identical": bool(final and binary_hash(dest / "restart_flow.dat") == final["restart"]["sha256"]
                                          and binary_hash(dest / "surface_flow.vtk") == final["wall_sha256"]),
    }
    analysis = assess(rows)
    result = {"records": len(rows), "checks": checks, "linear_target_misses": misses,
              "reference_history_screen": assess(base), "candidate_history_screen": analysis,
              "last_100_worst_log_residuals": {
                  label: {k: max(v[k] for v in data[-100:]) for k in ("rms[Rho]", "rms[LM_1]", "rms[LM_2]")}
                  for label, data in (("candidate", rows), ("reference", base)) if len(data) >= 100},
              "states": states, "errors": errors, "numerical_screen_passed": all(checks.values()) and analysis["steady_history_screen_passed"],
              "aerodynamic_validated": False, "qualified_coefficients": None}
    (dest / "comparison.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("records", "checks", "linear_target_misses", "numerical_screen_passed")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "analyze"])
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    (run_case if args.action == "run" else analyze)(args.root)
