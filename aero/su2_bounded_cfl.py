"""Run an isolated bounded-CFL diagnostic from the archived E387 checkpoint."""
import json
import re
from pathlib import Path

from aero.su2_backend import run, binary_hash, read_history
from aero.su2_convergence import assess


SOURCE = Path("output/su2_continuation/20261112/sst_lm_block4")
DEST = Path("output/su2_cfl_bounded/20261115/linear_iter10")
EXECUTABLE = Path.home() / "AppData/Local/vawt-tools/SU2-8.6.0/bin/SU2_CFD.exe"


def main():
    if DEST.exists():
        raise FileExistsError(f"Preserving prior output; choose a new destination: {DEST}")
    if not EXECUTABLE.is_file():
        raise FileNotFoundError(EXECUTABLE)
    source_run = json.loads((SOURCE / "run.json").read_text())
    if source_run.get("status") != "batch_completed":
        raise ValueError("Source checkpoint run is not complete")
    restart = SOURCE / "restart_flow.dat"
    mesh = SOURCE / "ogrid_e387.su2"
    source_history = read_history(SOURCE / "stitched_history.csv")
    global_offset = int(source_history[-1]["Inner_Iter"]) + 1
    config = (SOURCE / "case.cfg").read_text()
    config, n = re.subn(
        r"^CFL_ADAPT_PARAM\s*=.*$",
        "CFL_ADAPT_PARAM= ( 0.1, 1.2, 1.0, 40.0, 0.001, 0 )",
        config,
        flags=re.MULTILINE,
    )
    if n != 1:
        raise ValueError("Expected exactly one adaptive CFL parameter line")
    config, n = re.subn(
        r"^LINEAR_SOLVER_ITER\s*=.*$",
        "LINEAR_SOLVER_ITER= 10",
        config,
        flags=re.MULTILINE,
    )
    if n != 1:
        raise ValueError("Expected exactly one linear-solver iteration setting")
    # AVG_CFL is diagnostic output only; all solver controls other than the
    # declared growth factor are preserved from the source configuration.
    config, n = re.subn(
        r"^(SCREEN_OUTPUT\s*=.*?)(\))\s*$",
        lambda m: m.group(1).rstrip() + ", AVG_CFL" + m.group(2),
        config,
        flags=re.MULTILINE,
    )
    if n != 1:
        raise ValueError("Could not add AVG_CFL to the one-line screen output")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    config_path = DEST.parent / "growth12_input.cfg"
    config_path.write_text(config)
    result = run(
        str(EXECUTABLE), config_path, mesh, DEST, iterations=301,
        timeout_s=1200, threads=1, restart_source=restart,
        iteration_offset=global_offset,
    )
    saved_config = (DEST / "case.cfg").read_text()
    expected = config.replace("ITER= 2001", "ITER= 301")
    if saved_config != expected:
        raise RuntimeError("Runner altered controls beyond iteration/history routing")
    log = (DEST / "solver.log").read_text(errors="replace")
    if "AVG_CFL" not in log:
        raise RuntimeError("SU2 did not report the requested average CFL field")
    report = {
        "run": result,
        "source_checkpoint_sha256": binary_hash(restart),
        "source_history_sha256": binary_hash(SOURCE / "stitched_history.csv"),
        "source_global_updates": global_offset,
        "adaptive_schedule": {"factor_down": 0.1, "factor_up": 1.2,
                              "minimum_cfl": 1.0, "maximum_cfl": 40.0,
                              "acceptable_linear_residual": 0.001,
                              "start_iteration": 0},
        "changed_solver_control": "LINEAR_SOLVER_ITER=10 versus matched baseline 5",
        "bounded_cfl_schedule_held_fixed": True,
        "diagnostic_output_added": "AVG_CFL screen field",
        "iterations": len(read_history(DEST / "history.csv")),
        "steady_history_screen": assess(read_history(DEST / "history.csv")),
        "aerodynamic_validated": False,
        "actual_design_eligible": False,
        "main_checkpoint_modified": False,
    }
    (DEST / "bounded_cfl_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
