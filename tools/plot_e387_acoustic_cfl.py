import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);report=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(1,3,figsize=(12,4.3),layout='constrained')
    for label in ['cfl2','cfl20']:
        if report['cases'][label]['history_error']:continue
        rows=read_history(root/label/'history.csv');x=[v['Inner_Iter']+1 for v in rows]
        suffix='' if report['cases'][label]['batch_status']=='batch_completed' else ' (stopped)'
        for ax,key,title in zip(axes,['CD','rms[Rho]','Linear_Solver_Iterations'],['Drag coefficient','Density log10 RMS','Flow linear iterations']):
            ax.plot(x,[v[key] for v in rows],'-o',label=label+suffix,ms=3);ax.set_title(title);ax.set_xlabel('Completed branch updates');ax.grid(alpha=.25);ax.legend(fontsize=8)
    axes[-1].axhline(80,color='grey',ls='--')
    fig.suptitle('Acoustic-CFL headroom test: matched start at state 1733\nTen-update budget; numerical feasibility does not establish convergence or physical accuracy')
    fig.savefig(root/'comparison.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
