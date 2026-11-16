import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path('output/e387_reference_contours/20261115')


def plot():
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout='constrained', gridspec_kw={'width_ratios': [2, 1, 1]})
    for kind, color in [('design', 'tab:blue'), ('measured', 'tab:orange')]:
        for param, style in [('distance', '-'), ('centripetal', '--')]:
            points = np.loadtxt(ROOT/f'{kind}_{param}.csv', delimiter=',', skiprows=1)
            for ax in axes:
                ax.plot(points[:, 0], points[:, 1], style, color=color, lw=1, label=f'{kind}, {param}')
    axes[0].set_title('Table I interpolants (vertical scale enlarged)')
    axes[0].legend(fontsize=7)
    axes[1].set(xlim=(-.001, .02), ylim=(-.012, .021), title='Leading-edge detail')
    axes[2].set(xlim=(.97, 1.001), ylim=(-.0015, .006), title='Finite trailing-edge detail')
    for ax in axes:
        ax.set(xlabel='x/c', ylabel='z/c'); ax.grid(alpha=.2)
    fig.suptitle('Separate NASA reference contours; interpolation is a declared modeling choice')
    fig.savefig(ROOT/'contours.png', dpi=180); plt.close(fig)


if __name__ == '__main__':
    plot()
