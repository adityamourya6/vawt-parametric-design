"""Fresh-start SU2 diagnostic on the geometry-screened E387 mesh."""
import argparse
import gzip
import json
from pathlib import Path
import tempfile
import time

from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE


def protected(root, spec):
    control = Path(spec["control"])
    files = {control / name: digest for name, digest in spec["control_sha256"].items()}
    files.update({root / "mesh.su2.gz": spec["candidate_gzip_sha256"],
                  root / "analysis.json": spec["geometry_result_sha256"],
                  EXECUTABLE: spec["executable_sha256"]})
    if any(binary_hash(path) != digest for path, digest in files.items()):
        raise ValueError("Registered input changed")


def startup(root):
    spec = json.loads((root / "startup_protocol.json").read_text())
    protected(root, spec)
    geometry = json.loads((root / "analysis.json").read_text())
    if not geometry["geometry_development_screen_passed"]:
        raise ValueError("Candidate missed the registered geometry criteria")
    control = Path(spec["control"])
    folder = root / "startup3"
    with tempfile.TemporaryDirectory() as temp:
        mesh = Path(temp) / "mesh.su2"
        mesh.write_bytes(gzip.decompress((root / "mesh.su2.gz").read_bytes()))
        if binary_hash(mesh) != spec["candidate_raw_sha256"]:
            raise ValueError("Decompressed candidate disagrees with registration")
        start = time.monotonic()
        batch = run(EXECUTABLE, control / "case.cfg", mesh, folder, iterations=spec["updates"],
                    timeout_s=spec["timeout_s"], threads=1, history_fields=HISTORY, stop_condition=history_guard)
        elapsed = time.monotonic() - start
    protected(root, spec)
    rows = read_history(folder / "history.csv") if batch["history_rows"] else []
    misses = {field: sum(row[field] > -6 for row in rows)
              for field in ("LinSolRes", "LinSolResTurb", "LinSolResTrans")}
    state = None
    error = None
    endpoints_equal = False
    if len(rows) == spec["updates"]:
        try:
            state = snapshot(folder, len(rows) - 1, 0, geometry["quality"]["nodes"])
            endpoints_equal = (binary_hash(folder / "restart_flow.dat") == state["restart"]["sha256"]
                               and binary_hash(folder / "surface_flow.vtk") == state["wall_sha256"])
        except (OSError, ValueError, KeyError) as exc:
            error = str(exc)
    checks = {"batch_success": batch["status"] == "batch_completed",
              "matching_config": binary_hash(folder / "case.cfg") == spec["control_sha256"]["case.cfg"],
              "matching_mesh": batch["input_sha256"]["mesh.su2"] == spec["candidate_raw_sha256"],
              "consecutive_updates": [row["Inner_Iter"] for row in rows] == list(range(spec["updates"])),
              "fixed_cfl": bool(rows) and all(row["Min CFL"] == row["Max CFL"] == 20 for row in rows),
              "fresh": batch["restart"] is None and not (folder / "restart_input.dat").exists(),
              "all_inner_targets": bool(rows) and not any(misses.values()), "valid_endpoints": endpoints_equal,
              "valid_state_signs": bool(state and all(state["state_sign_checks"].values()))}
    result = {"wall_seconds": elapsed, "checks": checks, "linear_target_misses": misses,
              "state": state, "endpoint_error": error, "startup_feasible": all(checks.values()),
              "control_final": read_history(control / "history.csv")[-1], "candidate_final": batch["final_history"],
              "aerodynamic_validated": False, "qualified_coefficients": None, "limits": spec["limits"]}
    (folder / "startup_result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("wall_seconds", "checks", "linear_target_misses", "startup_feasible")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    startup(parser.parse_args().root)
