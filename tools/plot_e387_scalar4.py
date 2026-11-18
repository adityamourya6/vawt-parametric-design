import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    for label in ['r1','r4']:
        rows=read_history(root/label/'history.csv');x=[v['Inner_Iter']+1 for v in rows]
        for ax,key,title in zip(axes.flat,['rms[LM_2]','rms[LM_1]','CD','rms[Rho]'],
                                ['Transition-Re log10 RMS','Intermittency log10 RMS','Drag coefficient','Density log10 RMS']):
            ax.plot(x,[v[key] for v in rows],label=label);ax.set_title(title)
            ax.set_xlabel('Completed branch updates');ax.grid(alpha=.25);ax.legend()
    fig.suptitle('Shared SST/LM step factors 1 vs 4, fixed flow CFL 2\n20-update numerical sensitivity; no converged or validated aerodynamic result')
    fig.savefig(root/'comparison.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
