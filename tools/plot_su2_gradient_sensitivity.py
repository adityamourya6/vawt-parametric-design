"""Matched iteration-window plots for the saved E387 gradient experiment."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history
from aero.su2_gradient_sensitivity import CONTROL


def plot(root):
    root=Path(root)
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for label,folder in [('Green-Gauss control',CONTROL),('Weighted least squares',root/'wls')]:
        rows=read_history(folder/'history.csv')
        x=[r['Inner_Iter'] for r in rows]
        for ax,key in zip(axes.flat,['rms[Rho]','rms[LM_2]','CD','LinSolRes']):
            ax.plot(x,[r[key] for r in rows],label=label,lw=1.2)
            ax.set_xlabel('Local steady update index')
            ax.set_ylabel(key)
            ax.grid(alpha=.25)
    for ax,limit in [(axes[0,0],-13),(axes[0,1],-6),(axes[1,1],-6)]:
        ax.axhline(limit,color='gray',ls=':',lw=.9)
    axes[0,0].legend(fontsize=8)
    fig.suptitle('E387 matched gradient pilot: fixed CFL 25.393, cap 20\nChanged discrete operator requires its own adjustment; no physical validation')
    fig.savefig(root/'comparison.png',dpi=170)
    plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
