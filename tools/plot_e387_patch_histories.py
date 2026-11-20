"""Compare the saved force and residual histories at matching pseudo-iterations."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from aero.su2_backend import read_history


def plot(root):
    spec = json.loads((root / "continuous_protocol.json").read_text())
    case = root / "continuous301"
    series = [(read_history(Path(spec["control"]) / "run/history.csv"), "Original mesh", "#33567f"),
              (read_history(case / "history.csv"), "Revised mesh", "#b94b16")]
    fig, axes = plt.subplots(2, 3, figsize=(12.6, 6.4), constrained_layout=True)
    panels = [("CL", "Lift coefficient"), ("CD", "Drag coefficient"), ("CMz", "Moment coefficient"),
              ("rms[Rho]", "Density"), ("rms[LM_1]", "Intermittency"), ("rms[LM_2]", "Transition Reynolds number")]
    for index, ((key, title), ax) in enumerate(zip(panels, axes.flat)):
        for rows, label, color in series:
            steps = np.array([r["Inner_Iter"] + 1 for r in rows])
            values = [r[key] for r in rows]
            # Startup values can be orders of magnitude larger than the
            # developed forces. Label the omitted portion on the force panels.
            start = 20 if index < 3 else 0
            ax.plot(steps[start:], values[start:], linewidth=1.15, color=color, label=label,
                    linestyle="-" if label == "Original mesh" else "--")
        ax.grid(alpha=.2)
        ax.set_title(title)
        if index >= 3:
            ax.axhline(-13 if index == 3 else -6, color="#444", linewidth=.9, linestyle=":", label="Residual limit")
            ax.set_xlabel("Pseudo-time updates")
            ax.set_ylabel("log₁₀ RMS residual")
        else:
            ax.set_xlabel("Pseudo-time updates (from 21)")
    axes[0, 0].legend(loc="best", fontsize=8)
    axes[1, 0].legend(loc="best", fontsize=8)
    fig.suptitle("E387 freestream comparison at Reynolds number 200,000 and 2.04° incidence")
    fig.savefig(case / "comparison.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    plot(parser.parse_args().root)
