from pathlib import Path
import json
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.audit_e387_mesh_construction import ROOT, SOURCE
from aero.su2_residual_hotspots import read_mesh


def plot():
    saved = json.loads((ROOT/'measurements.json').read_text())
    points, _, markers = read_mesh(SOURCE/'ogrid_e387.su2')
    contour = points[np.r_[markers['Airfoil'][:, 0], markers['Airfoil'][-1, 1]]]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout='constrained', gridspec_kw={'width_ratios': [2, 1]})
    for ax in axes:
        ax.plot(contour[:, 0], contour[:, 1], 'k.-', ms=2, lw=.7, label='Tutorial mesh')
        cap = np.array(saved['cap_corner_xy'])
        ax.plot(cap[:, 0], cap[:, 1], 'ro-', ms=4, label='Straight cap endpoints')
        ax.grid(alpha=.2); ax.set(xlabel='Mesh X / nominal NASA x/c', ylabel='Mesh Y / nominal NASA z/c')
    le, te = np.array(saved['sampled_nose_xy']), np.array(saved['cap_midpoint_xy'])
    axes[0].plot([le[0], te[0]], [le[1], te[1]], 'b--', lw=.8, label='Sampled nose-to-cap chord')
    axes[0].set_title('Discrete chord construction (vertical scale enlarged)')
    axes[0].legend(fontsize=8)
    for values, label, marker in [([.00083, -.00083], 'NASA design TE', 's'),
                                  ([.00147, -.00098], 'NASA measured TE', 'x')]:
        axes[1].scatter([1., 1.], values, label=label, marker=marker, s=30)
    axes[1].set(xlim=(.9925, 1.001), ylim=(-.0015, .002), title='Trailing edge: nominal coordinates')
    axes[1].legend(fontsize=7)
    fig.suptitle('E387 mesh geometry audit: no scaling or registration applied')
    fig.savefig(ROOT/'construction.png', dpi=180); plt.close(fig)


if __name__ == '__main__':
    plot()
