"""Plot archived wall observations without assuming surface point ordering."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from aero.su2_wall_probe import read_surface


def plot(root):
    root = Path(root)
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout='constrained')
    for label, name, marker in [('Initial', 'initial', 'o'), ('After 300 updates', 'endpoint', 'x')]:
        points, fields = read_surface(root/name/'probe/surface_flow.vtk')
        values = [fields['Pressure_Coefficient'],
                  np.linalg.norm(fields['Skin_Friction_Coefficient'], axis=1),
                  fields['LM_gamma_eff'], fields['Y_Plus']]
        for ax, value in zip(axes.flat, values):
            ax.scatter(points[:, 0], value, s=8, marker=marker, alpha=.6, label=label)
    labels = ['Pressure coefficient', 'Skin-friction vector magnitude',
              'Effective wall intermittency', 'Wall y+']
    for ax, label in zip(axes.flat, labels):
        ax.set(xlabel='Mesh X coordinate', ylabel=label)
        ax.grid(alpha=.2)
    axes[0, 0].invert_yaxis()
    axes[0, 0].legend(fontsize=8)
    fig.suptitle('E387 wall-field evolution at unchanged physical settings\nSurface points; upper/lower branches both shown; diagnostic stability only')
    fig.savefig(root/'wall_comparison.png', dpi=170)
    plt.close(fig)


if __name__ == '__main__':
    import sys
    plot(sys.argv[1])
