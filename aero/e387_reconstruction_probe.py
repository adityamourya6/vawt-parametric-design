"""Test first-order flow reconstruction from native602 against the archived CFL20 control."""
import argparse
import gzip
import json
from pathlib import Path
import re
import tempfile

import numpy as np

from aero.e387_checkpoint_continuation import snapshot
from aero.e387_cfl200_residuals import SOURCE
from aero.e387_inner_tolerance import INNER
from aero.e387_preconditioned_long import history_guard
from aero.e387_trailing_edge_audit import alternation
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY

CONTROL = Path("output/e387_developed_cfl/20261119/matched10/cfl20")


def characterize(rows):
    values = np.array([r["CD"] for r in rows])
    step = np.diff(values)
    return {"cd_peak_to_peak_alternation":alternation(values)["alternating_peak_to_peak"],
            "cd_increment_sign_reversals":int(np.sum(step[:-1]*step[1:] < 0)),
            "cd_range":float(np.ptp(values)), "last_cd":float(values[-1]),
            "last_residuals":{k:rows[-1][k] for k in ("rms[Rho]","rms[LM_1]","rms[LM_2]")}}


def execute(root):
    control_meta = json.loads((CONTROL/"run.json").read_text())
    input_hash = control_meta["input_sha256"]
    restart = SOURCE/"restart_flow.dat"
    identity = {str(p):binary_hash(p) for p in [restart,CONTROL/"history.csv",CONTROL/"case.cfg",CONTROL/"mesh.su2.gz"]}
    if (binary_hash(EXECUTABLE) != EXPECTED_BINARY or control_meta["executable_sha256"] != EXPECTED_BINARY or
        identity[str(restart)] != input_hash["restart_input.dat"] or control_meta["iteration_offset"] != 602 or
        identity[str(CONTROL/"case.cfg")] != input_hash["case.cfg"]):
        raise ValueError("Archived control identities differ")
    original = options(CONTROL/"case.cfg")
    if original["MUSCL_TURB"] != "YES" or float(original["CFL_NUMBER"]) != 20:
        raise ValueError("Unexpected control")
    config,count = re.subn(r"^MUSCL_FLOW\s*=\s*YES[ \t]*$","MUSCL_FLOW= NO",(CONTROL/"case.cfg").read_text(),flags=re.M)
    if count!=1:
        raise ValueError("Unexpected flow reconstruction setting")
    root.mkdir(parents=True,exist_ok=False)
    (root/".gitignore").write_text("mesh.su2\nrestart_input.dat\n")
    (root/"input.cfg").write_text(config)
    protocol = {"inputs":identity,"binary_sha256":EXPECTED_BINARY,"mesh_sha256":input_hash["mesh.su2"],
                "controls":"Ten serial CFL20 updates, same native602, 600 s limit, same scalar reconstruction and inner controls.",
                "question":"Does first-order flow reconstruction suppress the short drag zigzag?",
                "test":"Require all linear targets and valid positive endpoint checks. Require at most two drag increment sign reversals "
                       "and at most half the control fitted alternating amplitude over all ten records. Check both to limit trend leakage.",
                "limits":"Changing the spatial operator can create a startup transient and changes accuracy. No coefficient or production setting promotion."}
    (root/"protocol.json").write_text(json.dumps(protocol,indent=2)+"\n")
    folder = root/"run"
    with tempfile.TemporaryDirectory() as tmp:
        mesh = Path(tmp)/"mesh.su2"
        mesh.write_bytes(gzip.decompress((CONTROL/"mesh.su2.gz").read_bytes()))
        if binary_hash(mesh)!=input_hash["mesh.su2"]:
            raise ValueError("Decompressed mesh changed")
        batch = run(EXECUTABLE,root/"input.cfg",mesh,folder,iterations=10,threads=1,timeout_s=600,
                    restart_source=restart,iteration_offset=602,history_fields=HISTORY,stop_condition=history_guard)
    if any(binary_hash(Path(p))!=digest for p,digest in identity.items()):
        raise ValueError("Registered reference changed")
    rows = read_history(folder/"history.csv") if batch["history_rows"] else []
    baseline = read_history(CONTROL/"history.csv")
    after = options(folder/"case.cfg")
    changes = {k:[original.get(k),after.get(k)] for k in original.keys()|after.keys() if original.get(k)!=after.get(k)}
    complete = batch["status"]=="batch_completed" and [r["Inner_Iter"] for r in rows]==list(range(10))
    state = snapshot(folder,9,602) if complete else None
    checks = {"complete":complete, "config":changes=={"MUSCL_FLOW":["YES","NO"]},
              "identical_start":batch["input_sha256"]["restart_input.dat"]==input_hash["restart_input.dat"],
              "control_history":[r["Inner_Iter"] for r in baseline]==list(range(10)),
              "linear_targets":complete and all(row[k]<=-6 for row in rows+baseline for k in INNER),
              "endpoint":bool(state and all(state["state_sign_checks"].values()) and
                              state["restart"]["sha256"]==binary_hash(folder/"restart_flow.dat") and
                              state["wall_sha256"]==binary_hash(folder/"surface_flow.vtk"))}
    x = characterize(baseline)
    y = characterize(rows) if complete else None
    ratio = y["cd_peak_to_peak_alternation"]/x["cd_peak_to_peak_alternation"] if y else None
    passed = bool(all(checks.values()) and ratio<=.5 and y["cd_increment_sign_reversals"]<=2)
    result = {"checks":checks,"changed_options":changes,"control":x,"candidate":y,"amplitude_ratio":ratio,
              "short_suppression_screen_passed":passed,"snapshot":state,"qualified_coefficients":None}
    (root/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="snapshot"},indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    execute(parser.parse_args().destination)
