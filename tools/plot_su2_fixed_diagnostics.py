"""Render stored numerical diagnostic histories; no aerodynamic promotion."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(root):
    root=Path(root)
    fig,axes=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
    for label in ['cfl25','cfl100']:
        rows=read_history(root/label/'history.csv')
        x=[r['Inner_Iter'] for r in rows]
        for axis,key in zip(axes.flat,['rms[LM_2]','rms[Rho]','CD','LinSolRes']):
            axis.plot(x,[r[key] for r in rows],label=label)
            axis.set_xlabel('Local steady update index')
            axis.set_ylabel(key)
            axis.grid(alpha=.25)
    axes[0,0].axhline(-6,color='gray',linestyle=':',label='Existing local screen')
    axes[0,1].axhline(-13,color='gray',linestyle=':')
    axes[1,1].axhline(-6,color='gray',linestyle=':')
    axes[0,0].legend()
    fig.suptitle('E387 fixed-CFL pilot, linear cap 20: numerical diagnostics')
    fig.savefig(root/'comparison.png',dpi=180)
    plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
