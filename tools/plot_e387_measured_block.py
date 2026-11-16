"""Compare unqualified startup and endpoint wall observations."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.e387_measured_convergence import SOURCE
from aero.su2_wall_probe import read_surface
from aero.plot_su2_convergence import plot as convergence_plot


def plot(root):
    root = Path(root)
    convergence_plot(root/'run')
    fig, axes = plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for label, path, marker in [('Startup update 1', SOURCE/'import_probe/surface_flow.vtk', 'o'),
                              ('Block endpoint update 301', root/'run/surface_flow.vtk', 'x')]:
        points, fields = read_surface(path)
        values = [fields['Pressure_Coefficient'], np.linalg.norm(fields['Skin_Friction_Coefficient'], axis=1),
                  fields['LM_gamma_eff'], fields['Y_Plus']]
        for ax, value in zip(axes.flat, values):
            ax.scatter(points[:,0], value, s=5, marker=marker, alpha=.5, label=label)
    for ax, label in zip(axes.flat, ['Pressure coefficient', 'Skin-friction vector magnitude', 'Effective wall intermittency', 'Wall y+']):
        ax.set(xlabel='Nominal x/c', ylabel=label); ax.grid(alpha=.2)
    axes[0,0].invert_yaxis(); axes[0,0].legend(fontsize=8)
    axes[1,1].axhline(1., color='black', ls=':', lw=.8)
    fig.suptitle('Measured E387 mesh: startup-to-endpoint wall changes\nBoth observations unqualified; this comparison is not a settled-window convergence test')
    fig.savefig(root/'wall_evolution.png',dpi=170); plt.close(fig)


if __name__ == '__main__':
    import sys
    plot(sys.argv[1])
