"""Show full fork histories and limited nominal-CFL-budget comparison."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history
from aero.e387_cfl_comparison import CASES


def plot(root):
    root = Path(root)
    fig, axes = plt.subplots(2,3,figsize=(13,7),layout='constrained')
    for label, cfl in CASES:
        rows = read_history(root/label/'history.csv'); n = [r['Inner_Iter']+1 for r in rows]
        name = f'CFL={cfl:g}'
        for ax, key in zip(axes[0], ['rms[Rho]', 'rms[LM_2]', 'CD']):
            ax.plot(n, [r[key] for r in rows], label=name)
        for ax, key in zip(axes[1], ['rms[Rho]', 'rms[LM_2]', 'CD']):
            chosen = [(i*cfl, r[key]) for i,r in zip(n,rows) if i*cfl <= 25]
            ax.plot([pair[0] for pair in chosen], [pair[1] for pair in chosen], label=name)
    for i, row in enumerate(axes):
        for ax, key in zip(row, ['Density log10 RMS', 'Transition-Re log10 RMS', 'Diagnostic drag coefficient']):
            ax.set(ylabel=key, xlabel='Continuation updates' if i == 0 else 'Nominal sum(CFL), not physical time')
            ax.grid(alpha=.2)
            if i == 1:
                ax.set_xlim(0,25)
    axes[0,0].legend(fontsize=9)
    fig.suptitle('Measured E387: identical checkpoint, only fixed CFL changes\nShort numerical diagnostics; no convergence or aerodynamic qualification')
    fig.savefig(root/'comparison.png',dpi=170); plt.close(fig)


if __name__ == '__main__':
    import sys
    plot(sys.argv[1])
