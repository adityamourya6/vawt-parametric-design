"""Render the archived diagnostic campaign without rerunning the solver."""
import json
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.blade_element import rotation, relative_velocity


def render(root):
    root = Path(root)
    geometry = json.loads(Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json').read_text())
    fig, axes = plt.subplots(3, 1, figsize=(10, 11), constrained_layout=True)
    for index in [0, 4, 8, 12, 16]:
        station = geometry['stations'][index]
        p = np.array(station['shape']['coordinates'])
        axes[0].plot(p[:,0], p[:,1], label=f's={station["s"]:g}')
    axes[0].set(xlabel='x / chord: rounded LE → sharp TE', ylabel='y / chord',
        title='Actual CAD sections — baseline, no profile substitution', aspect='equal')
    axes[0].legend(ncol=5, fontsize=9); axes[0].grid(alpha=.2)
    station = geometry['stations'][0]
    for sign, label in [(1, 'Positive CAD phase (−Y rotation axis)'), (-1, 'Opposite motion (+Y), diagnostic only')]:
        phases = np.arange(360)*np.pi/180; alpha = []
        omega = sign*2*6/geometry['reference_geometry']['radius_m']
        for phase in phases:
            rot = rotation(phase); r = rot@station['quarter_chord_m']
            w = relative_velocity(r, omega, [6.,0.,0.])
            ec = rot@station['strip_frame']['chord']; en = rot@station['strip_frame']['normal']
            alpha.append(np.degrees(np.arctan2(w@en, w@ec)))
        axes[1].scatter(np.degrees(phases), alpha, s=4, label=label)
    axes[1].axhspan(-8,8,color='green',alpha=.12,label='Initial small-angle probe range')
    axes[1].set(xlabel='Rotor phase (degrees)', ylabel='Signed incidence (degrees)', ylim=(-185,185),
        title='Baseline bottom strip: U=6 m/s, TSR=2, zero induction')
    axes[1].legend(fontsize=8); axes[1].grid(alpha=.2)
    data = json.loads((root/'numerical_matrix/summary.json').read_text())
    matrix = np.array([[r['status']=='converged' for r in run['samples']] for run in data['runs']])
    axes[2].imshow(matrix, vmin=0, vmax=1, cmap='RdYlGn', aspect='auto')
    axes[2].set_yticks(range(4), [r['run'] for r in data['runs']])
    axes[2].set_xticks(range(5), [-8,-4,0,4,8])
    axes[2].set(xlabel='Requested incidence (degrees)', title='Re=100,000 numerical controls: green = saved converged point')
    for i in range(4):
        for j in range(5):
            axes[2].text(j,i,'saved' if matrix[i,j] else 'missing',ha='center',va='center',fontsize=9)
    fig.suptitle('Polar applicability diagnosis — geometry preserved; no aerodynamic validation', fontsize=12)
    fig.savefig(root/'diagnosis.png', dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    render(sys.argv[1])
