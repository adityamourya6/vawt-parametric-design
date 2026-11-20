"""Summarize the completed E387 comparison without releasing polar coefficients."""
import argparse
import json
from pathlib import Path

from tools.plot_e387_patch_histories import plot


def report(root):
    folder = root / "continuous301"
    result = json.loads((folder / "comparison.json").read_text())
    batch = json.loads((folder / "run.json").read_text())
    minutes = json.loads((folder / "timing.json").read_text())["wall_seconds"] / 60
    passed = result["numerical_screen_passed"]
    integrity = all(result["checks"].values())
    count = result["records"]
    geometry = json.loads((root / "analysis.json").read_text())
    change = (f"The experiment moved {len(geometry['changed_node_ids'])} vertices inside a closed cavity "
              "and verified identical exterior coordinates and cell connectivity."
              if geometry.get("verified_exterior") else
              "The candidate combines a changed fan mesh with three relocated interior vertices.")
    lines = ["# Patched E387 mesh at 301 requested updates", "",
             f"The revised mesh completed {count} of 301 requested updates in {minutes:.1f} minutes. "
             f"The solver and checkpoint integrity checks {'passed' if integrity else 'failed'}. "
             f"The combined steady numerical screen {'passed' if passed else 'did not pass'}.", "",
             "Both cases use the same freestream initialization, Reynolds number of 200000, "
             "2.04-degree incidence and CFL of 20. The control is the archived original mesh. " + change, ""]
    if batch.get("stop_reason") or batch.get("timed_out"):
        lines.extend([f"Solver termination: {batch.get('stop_reason') or 'wall-time limit'}.", ""])
    if not integrity:
        failed = [name for name, value in result["checks"].items() if not value]
        lines.extend(["Failed integrity checks: " + ", ".join(failed) + ".", ""])
    ref, new = result["reference_history_screen"], result["candidate_history_screen"]
    if "force_checks" in new:
        lines.extend(["| Final 100-update relative span | Original mesh | Patched mesh | Limit |",
                      "|---|---:|---:|---:|"])
        for field in ("CL", "CD", "CMz"):
            a, b = (100 * s["force_checks"][field]["last_window_relative_span"] for s in (ref, new))
            lines.append(f"| {field} | {a:.3f}% | {b:.3f}% | <0.1% |")
        lines.extend(["", "| Largest successive window-mean change | Original mesh | Patched mesh | Limit |",
                      "|---|---:|---:|---:|"])
        for field in ("CL", "CD", "CMz"):
            a, b = (100 * s["force_checks"][field]["max_successive_relative_mean_change"] for s in (ref, new))
            lines.append(f"| {field} | {a:.3f}% | {b:.3f}% | <0.1% |")
        lines.extend(["", "| Worst log10 RMS residual over final 100 updates | Original mesh | Patched mesh | Limit |",
                      "|---|---:|---:|---:|"])
        worst = result["last_100_worst_log_residuals"]
        for key, limit in (("rms[Rho]", -13), ("rms[LM_1]", -6), ("rms[LM_2]", -6)):
            lines.append(f"| {key} | {worst['reference'][key]:.4f} | {worst['candidate'][key]:.4f} | ≤{limit} |")
    lines.extend(["", "Inner target misses (flow, turbulence, transition): " +
                  ", ".join(str(result["linear_target_misses"][k]) for k in ("LinSolRes", "LinSolResTurb", "LinSolResTrans")) + ".",
                  "", "The measured response applies to this mesh comparison at the specified update budget. "
                  "Physical accuracy, the actual rotor airfoil polars and DMS optimization labels remain unverified.", ""])
    if count > 0:
        plot(root)
        lines.extend(["![Force and residual histories](comparison.png)", ""])
    (folder / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    return (f"E387 patched-mesh comparison completed {count}/301 updates in {minutes:.1f} minutes. "
            f"Numerical screen {'passed' if passed else 'did not pass'}. Physical validation remains open.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(report(parser.parse_args().root))
