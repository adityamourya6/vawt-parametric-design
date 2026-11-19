"""Draw the two trailing-edge meshes in the registered comparison window."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LogNorm
import numpy as np

from aero.e387_boundary_mesh import read_su2


def plot(root):
    result = json.loads((root / "analysis.json").read_text())
    x0, x1, y0, y1 = json.loads((root / "experiment.json").read_text())["box"]
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 5.0), constrained_layout=True, sharey=True)
    norm = LogNorm(1e-10, 1e-6, clip=True)
    for ax, count in zip(axes, [7, 28]):
        points, cells, _ = read_su2(root / f"fan{count}/mesh.su2")
        for size in (3, 4):
            xy = points[np.asarray([cell for cell in cells if len(cell) == size])]
            lo, hi = xy.min(axis=1), xy.max(axis=1)
            xy = xy[(hi[:, 0] >= x0) & (lo[:, 0] <= x1) & (hi[:, 1] >= y0) & (lo[:, 1] <= y1)]
            if not len(xy):
                continue
            offset = xy - xy[:, :1, :]
            x, y = offset[:, :, 0], offset[:, :, 1]
            area = np.abs((x * np.roll(y, -1, axis=1) - y * np.roll(x, -1, axis=1)).sum(axis=1)) / 2
            collection = PolyCollection(xy, array=area, norm=norm, cmap="viridis",
                                        edgecolors="#1f2937", linewidths=.24)
            ax.add_collection(collection)
        metric = result["cases"][str(count)]["box_metrics"]
        edge = np.asarray(metric["maximum_edge_xy"])
        ax.plot(*edge.T, color="#ff594a", linewidth=2.4, label="Largest adjacent-area ratio")
        ax.set(xlim=(x0, x1), ylim=(y0, y1), aspect="equal", xlabel="x / chord",
               title=f"Fan setting {count}   |   Maximum ratio {metric['maximum']:.2f}")
        ax.tick_params(labelrotation=20)
    axes[0].set_ylabel("y / chord")
    axes[0].legend(loc="lower left", fontsize=8)
    fig.colorbar(collection, ax=axes, shrink=.74, label="Cell area / chord²", extend="both")
    fig.suptitle("Mesh spacing at the upper trailing edge of the E387 airfoil")
    fig.savefig(root / "fan_mesh_comparison.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    plot(parser.parse_args().root)
