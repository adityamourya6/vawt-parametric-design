"""Test inexact inner solves on the original E387 mesh at a common native state."""
import argparse
import gzip
import json
from pathlib import Path
import re
import tempfile

import numpy as np
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY

CONTROL = Path("output/e387_high_cfl_probe/20261119/matched10/cfl20")
SOURCE = Path("output/e387_fresh_convergence/20261118/continuous301/run")
INNER = ("LinSolRes", "LinSolResTurb", "LinSolResTrans")
OUTER = ("rms[Rho]", "rms[LM_1]", "rms[LM_2]")


def compare(control, candidate):
    if len(control) != 10 or len(candidate) != 10:
        raise ValueError("Ten matched updates required")
    force = {}
    for key in ("CL", "CD", "CMz"):
        x = np.array([r[key] for r in control])
        y = np.array([r[key] for r in candidate])
        span = float(np.ptp(x))
        diff = float(np.max(np.abs(x-y)))
        force[key] = {"control_span": span, "maximum_paired_difference": diff,
                      "fraction_of_control_span": diff/span if span > 0 else None}
    residual = {key: max(abs(a[key]-b[key]) for a,b in zip(control,candidate)) for key in OUTER}
    insensitive = (all(f["fraction_of_control_span"] is not None and f["fraction_of_control_span"] <= .01
                       for f in force.values()) and max(residual.values()) <= .05)
    return {"force_changes": force, "maximum_paired_log_residual_change": residual,
            "inside_insensitivity_thresholds": insensitive}


def prepare(root):
    previous = json.loads((CONTROL/"run.json").read_text())
    if previous["input_sha256"]["restart_input.dat"] != binary_hash(SOURCE/"restart_flow.dat"):
        raise ValueError("Archived native state differs")
    if previous["executable_sha256"] != EXPECTED_BINARY:
        raise ValueError("Reference executable differs")
    before = (CONTROL/"case.cfg").read_text()
    cfg, count = re.subn(r"^LINEAR_SOLVER_ERROR\s*=\s*1E-6\s*$", "LINEAR_SOLVER_ERROR= 1E-8", before, flags=re.M)
    if count != 1:
        raise ValueError("Unexpected control tolerance")
    pinned = [CONTROL/name for name in ("case.cfg","history.csv","run.json","mesh.su2.gz")]
    pinned += [SOURCE/"restart_flow.dat", CONTROL/"restart_input.dat"]
    spec = {"control": str(CONTROL), "input_sha256": {str(p):binary_hash(p) for p in pinned},
            "mesh_sha256": previous["input_sha256"]["mesh.su2"], "executable_sha256": EXPECTED_BINARY,
            "question": "Does a 100-fold tighter linear-solver tolerance materially change the original mesh force drift?",
            "controls": "Same native301, original mesh, CFL20, cap200, ten updates, one thread, 600-second limit.",
            "analysis": "Compare all matched records. Require finite states, ten consecutive records, all inner targets met, "
                        "and only LINEAR_SOLVER_ERROR changed. Treat trajectories as locally insensitive if every force difference "
                        "is at most 1% of its control ten-record span and all three outer log-RMS differences are at most 0.05.",
            "limits": "A short sensitivity diagnostic cannot establish steady convergence or experimental accuracy."}
    root.mkdir(parents=True, exist_ok=False)
    (root/".gitignore").write_text("mesh.su2\nrestart_input.dat\n")
    (root/"input.cfg").write_text(cfg)
    spec["candidate_config_sha256"] = binary_hash(root/"input.cfg")
    (root/"protocol.json").write_text(json.dumps(spec,indent=2)+"\n")


def experiment(root):
    spec = json.loads((root/"protocol.json").read_text())
    def verify():
        files = {Path(p): sha for p,sha in spec["input_sha256"].items()}
        files.update({EXECUTABLE:spec["executable_sha256"], root/"input.cfg":spec["candidate_config_sha256"]})
        if any(binary_hash(p) != sha for p,sha in files.items()):
            raise ValueError("Registered inputs changed")
    verify()
    dest = root/"run"
    with tempfile.TemporaryDirectory() as temp:
        mesh = Path(temp)/"mesh.su2"
        mesh.write_bytes(gzip.decompress((CONTROL/"mesh.su2.gz").read_bytes()))
        if binary_hash(mesh) != spec["mesh_sha256"]:
            raise ValueError("Mesh differs")
        batch = run(EXECUTABLE,root/"input.cfg",mesh,dest,iterations=10,threads=1,timeout_s=600,
                    restart_source=SOURCE/"restart_flow.dat",iteration_offset=301,history_fields=HISTORY,
                    stop_condition=history_guard)
    verify()
    a, b = options(CONTROL/"case.cfg"), options(dest/"case.cfg")
    diff = {k:[a.get(k), b.get(k)] for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    y = read_history(dest/"history.csv") if batch["history_rows"] else []
    x = read_history(CONTROL/"history.csv")
    state = snapshot(dest,9,301) if batch["status"]=="batch_completed" and len(y)==10 else None
    checks = {"batch_complete": batch["status"]=="batch_completed", "same_start": binary_hash(dest/"restart_input.dat")==binary_hash(CONTROL/"restart_input.dat"),
              "paired_settings":diff=={"LINEAR_SOLVER_ERROR":["1E-6","1E-8"]},
              "consecutive": [r["Inner_Iter"] for r in y]==list(range(10)),
              "control_targets":all(r[k]<=-6 for r in x for k in INNER),
              "tightened_targets":bool(y) and all(r[k]<=-8 for r in y for k in INNER),
              "checked_endpoint":bool(state and all(state["state_sign_checks"].values()) and
                                      binary_hash(dest/"restart_flow.dat")==state["restart"]["sha256"] and
                                      binary_hash(dest/"surface_flow.vtk")==state["wall_sha256"])}
    paired = compare(x,y) if len(y)==len(x)==10 else None
    summary = {"checks":checks, "paired":paired, "only_changed_option":diff, "snapshot":state,
               "locally_insensitive":bool(all(checks.values()) and paired and paired["inside_insensitivity_thresholds"]),
               "flow_linear_iterations":{k:[v["Linear_Solver_Iterations"] for v in rows] for k,rows in (("control",x),("candidate",y))},
               "physical_validation":False, "qualified_coefficients":None}
    (root/"analysis.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps({k:summary[k] for k in ("checks","paired","locally_insensitive")},indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare","run"])
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    (prepare if args.action == "prepare" else experiment)(args.root)
