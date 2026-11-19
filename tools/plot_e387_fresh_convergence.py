"""Plot initial-state sensitivity without calling it physical time or accuracy."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.e387_fresh_convergence import WARM
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination); result=json.loads((root/'analysis.json').read_text())
    fresh=read_history(root/'run/history.csv') if not result['history_parse_error'] else []
    warm=read_history(WARM/'cfl20/history.csv')
    fig,axes=plt.subplots(3,2,figsize=(11,10),layout='constrained')
    for label,rows in [('fresh',fresh),('warm from1733',warm)]:
        if not rows:continue
        x=[v['Inner_Iter']+1 for v in rows]
        for ax,key in zip(axes.flat,['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]']):
            ax.plot(x,[v[key] for v in rows],label=label);ax.set_title(key);ax.grid(alpha=.25)
            ax.set_xlabel('Completed branch updates');ax.legend(fontsize=8)
    fig.suptitle('CFL20 initial-state sensitivity: complete recorded histories\nDifferent starting states; no common-state speedup or accuracy claim')
    fig.savefig(root/'histories.png',dpi=150);plt.close(fig)
    if len(fresh)<100:return
    fig,axes=plt.subplots(1,3,figsize=(12,4),layout='constrained')
    for label,rows in [('fresh',fresh),('warm from1733',warm)]:
        rows=rows[-100:]
        for ax,key in zip(axes,['CL','CD','CMz']):
            ax.plot([v['Inner_Iter']+1 for v in rows],[v[key] for v in rows],label=label)
            ax.set_title(key);ax.set_xlabel('Completed branch updates');ax.grid(alpha=.25);ax.legend(fontsize=8)
    fig.suptitle('Last100 recorded force histories (startup omitted only in this view)\nFull histories retained separately; no aerodynamic qualification')
    fig.savefig(root/'late_forces.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
