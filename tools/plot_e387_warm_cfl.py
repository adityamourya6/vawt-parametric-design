"""Short-probe histories, explicitly excluded from aerodynamic qualification."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(root):
    root=Path(root);fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    for label in ['cfl2','cfl5']:
        rows=read_history(root/label/'history.csv');x=[r['Inner_Iter']+1 for r in rows]
        for ax,key,title in zip(axes.flat,['CD','rms[Rho]','rms[LM_2]','Linear_Solver_Iterations'],
                                ['Drag coefficient','Density log10 RMS','Transition-Re log10 RMS','Flow linear iterations']):
            ax.plot(x,[r[key] for r in rows],label=label);ax.set_title(title);ax.set_xlabel('Completed branch updates');ax.grid(alpha=.25);ax.legend()
    fig.suptitle('Matched start at lineage 1409: fixed CFL 2 vs 5\nShort numerical sensitivity; no converged or validated aerodynamic result')
    fig.savefig(root/'comparison.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
