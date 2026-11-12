"""Plot matched numerical forks with common axes and no experimental fitting."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(root):
    root=Path(root)
    fig,axes=plt.subplots(3,1,figsize=(9,8),sharex=True,layout='constrained')
    for label,title in [('adaptive','Adaptive CFL'),('fixed','Fixed CFL=1')]:
        rows=read_history(root/label/'history.csv');x=[r['Inner_Iter'] for r in rows]
        for ax,key in zip(axes,['CL','CD','rms[LM_2]']):
            ax.plot(x,[r[key] for r in rows],label=title,lw=1.4)
    axes[0].set_ylabel('Cl');axes[1].set_ylabel('Cd')
    axes[2].set_ylabel('Re-theta equation\nreported log10 RMS')
    axes[2].axhline(-6,color='black',ls='--',lw=1,label='Transition target')
    axes[2].set_xlabel('Local fork iteration (not physical time)')
    for ax in axes:
        ax.grid(True,alpha=.25);ax.legend(fontsize=8);ax.ticklabel_format(axis='y',useOffset=False)
    fig.suptitle('CFL adaptation diagnostic from the same 5,004-update checkpoint\nOne control changed; neither fork converged')
    fig.savefig(root/'comparison.png',dpi=160);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
