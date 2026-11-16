"""Show both complete matched-start histories and unchanged residual limits."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(root):
    root = Path(root)
    fig, axes = plt.subplots(2, 3, figsize=(12, 7), layout='constrained')
    keys = ['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]']
    for label in ['off','on']:
        rows = read_history(root/label/'history.csv')
        for ax,key in zip(axes.flat,keys):
            ax.plot([r['Inner_Iter'] for r in rows],[r[key] for r in rows],label=label, lw=1.2)
    for ax,key in zip(axes.flat,keys):
        ax.set_title(key); ax.set_xlabel('Branch pseudo-iteration'); ax.grid(alpha=.25)
        ax.legend(title='LOW_MACH_PREC', fontsize=8)
        if key.startswith('rms'):
            limit = -13 if key == 'rms[Rho]' else -6
            ax.axhline(limit,color='black',ls='--',lw=.8); ax.set_ylabel('log10 RMS')
    fig.suptitle('E387 matched start: implicit low-Mach preconditioning\n100-update diagnostics; neither branch qualifies a steady polar')
    fig.savefig(root/'comparison.png',dpi=150); plt.close(fig)


if __name__ == '__main__':
    import sys
    plot(sys.argv[1])
