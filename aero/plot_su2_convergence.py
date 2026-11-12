"""Plot full steady-iteration histories without discarding startup samples."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(folder):
    folder=Path(folder);rows=read_history(folder/'history.csv')
    x=[r['Inner_Iter'] for r in rows]
    fig,axes=plt.subplots(3,1,figsize=(9,8),sharex=True,layout='constrained')
    for ax,key in zip(axes[:2],['CL','CD']):
        ax.plot(x,[r[key] for r in rows],lw=1);ax.set_ylabel(key)
    for key in ['rms[Rho]','rms[LM_1]','rms[LM_2]']:
        axes[2].plot(x,[r[key] for r in rows],label=key,lw=1)
    axes[2].axhline(-6,color='black',ls='--',lw=.8,label='Transition screen (-6)')
    axes[2].set_ylabel('log10 RMS');axes[2].set_xlabel('Steady inner iteration')
    axes[2].legend(fontsize=8)
    for ax in axes:ax.grid(True,alpha=.25)
    fig.suptitle('E387 SST-LM: force and transition history\nIteration count alone is not convergence')
    fig.savefig(folder/'convergence.png',dpi=160);plt.close(fig)


if __name__=='__main__':plot(sys.argv[1])
