"""Plot the implemented analytic angle/rate law, separate from CAD feasibility."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from profile_placement import BASELINE, twist_angle_deg, twist_rate_deg


def main():
    target = ROOT/'output/helical_control_trials/step05/twist_law.png'
    if target.exists():
        raise FileExistsError('Preserve the existing plot')
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.2), sharey=True)
    s = np.linspace(0, 1, 1001)
    for a, color in [(-.4, '#24749b'), (0., '#5d6570'), (.4, '#c46b24')]:
        settings = dict(BASELINE, twist_distribution=a)
        label = f'a = {a:+.1f}'
        axes[0].plot(twist_angle_deg(s, settings), s*410, label=label, color=color, lw=2)
        axes[0].scatter([twist_angle_deg(.5, settings)], [205], color=color, s=35)
        axes[1].plot(abs(twist_rate_deg(s, settings))/410, s*410, label=label, color=color, lw=2)
    axes[0].set(xlabel='Global guide angle (degrees)', ylabel='Height Y (mm)', title='Same endpoint angles; shifted middle section')
    axes[1].set(xlabel='Angular-speed magnitude (degrees/mm)', title='Positive a concentrates twist toward the bottom')
    for ax in axes:
        ax.set_ylim(0, 410); ax.grid(alpha=.22); ax.legend(frameon=False, loc='best')
    fig.suptitle(r'$\theta(s)=75^\circ+123^\circ[1-s-a\,s(1-s)]$', fontsize=15)
    fig.text(.5, .02, 'Analytic law only. Native solid and radius gates determine candidate feasibility.', ha='center', fontsize=9, color='#5d6570')
    fig.tight_layout(rect=[0, .06, 1, .94]); fig.savefig(target, dpi=160); plt.close(fig)


if __name__ == '__main__':
    main()
