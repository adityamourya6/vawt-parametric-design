"""Check whether the early wall-shear explanation persists in the saved continuation."""
import argparse
import json
from pathlib import Path

from aero.e387_slow_drag import CONTROL, INDICES, measure
from aero.su2_backend import binary_hash, read_history

SOURCE = Path("output/e387_high_cfl_long/20261119/continuous301")


def audit(dest):
    folder = SOURCE/"run"
    receipt = json.loads((SOURCE/"analysis.json").read_text())
    batch = json.loads((folder/"run.json").read_text())
    parent = json.loads((CONTROL/"analysis.json").read_text())["snapshots"][-1]
    offset = parent["completed_lineage_updates"]
    if (not receipt["limited_numerical_checks_passed"] or not receipt["full_budget_completed"]
        or batch["iteration_offset"] != offset or parent["local_inner_iter"] != 300
        or batch["input_sha256"]["restart_input.dat"] != parent["restart"]["sha256"]):
        raise ValueError("Continuation integrity or parent checkpoint mismatch")
    states = {r["local_inner_iter"]:r for r in receipt["snapshots"]}
    if any(states[i]["completed_lineage_updates"] != offset+i+1 for i in INDICES):
        raise ValueError("Unexpected snapshot numbering")
    rows = read_history(folder/"history.csv")
    if any(batch["final_history"][k] != rows[-1][k] for k in ("CD","CL","CMz")):
        raise ValueError("History endpoint differs from run receipt")
    data = measure(folder, folder/"mesh.su2", states)
    intervals = {}
    for label, values in data.pop("intervals").items():
        start, end = (int(v)+offset for v in label.split("-"))
        intervals[f"{start}-{end}"] = values
    full = intervals["352-602"]
    for key in ("total_delta_cd","pressure_delta_cd","tangential_delta_cd","unresolved_remainder_delta_cd"):
        parts = [intervals[f"{a+1+offset}-{b+1+offset}"][key] for a,b in zip(INDICES,INDICES[1:])]
        if abs(sum(parts)-full[key]) > 1e-12:
            raise ValueError("Fifty-update force contributions fail to telescope")
    data.update({"lineage_intervals":intervals,"parent_restart_sha256":parent["restart"]["sha256"],
                 "source_receipt_sha256":binary_hash(SOURCE/"analysis.json"),
                 "steady_history_screen_passed":receipt["combined_numerical_screen_passed"],
                 "qualified_coefficients":None})
    lines = ["# E387 drag budget later in the solver trajectory","",
             "The original mesh was restarted at update 301 with CFL 200 and a linear iteration cap of 200. "
             "The table uses cumulative solver updates. The continuation contains 301 consecutive local updates. "
             "Both state age and numerical settings differ from the early CFL 20 run.","",
             "| Cumulative updates | Total drag change | Pressure | Tangential friction | Remainder |",
             "|---|---:|---:|---:|---:|"]
    for label,v in intervals.items():
        lines.append(f"| {label} | {v['total_delta_cd']:.8f} | {v['pressure_delta_cd']:.8f} | "
                     f"{v['tangential_delta_cd']:.8f} | {v['unresolved_remainder_delta_cd']:.8f} |")
    late = intervals["502-602"]
    for name, key in [("Friction","tangential_delta_cd"),("Pressure","pressure_delta_cd")]:
        lines += ["",f"{name} accounts for {100*late[key]/late['total_delta_cd']:.2f}% of the signed net drag change over updates 502 to 602."]
    lines += ["","The five short intervals sum to the full 250-update difference. A signed share above 100% "
              "indicates that other contributions offset part of that change. These are steady-solver iterations. "
              "The archived convergence thresholds and physical-validation requirements still apply."]
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"analysis.json").write_text(json.dumps(data,indent=2)+"\n")
    (dest/"REPORT.md").write_text("\n".join(lines)+"\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    audit(parser.parse_args().destination)
