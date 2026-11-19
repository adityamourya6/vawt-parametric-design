"""Plot the registered short scalar-operator comparison."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(3,2,figsize=(12,9),layout='constrained')
    names=[('rms[Rho]','Density log10 RMS','CL','Lift coefficient'),
           ('rms[LM_1]','Intermittency log10 RMS','CD','Drag coefficient'),
           ('rms[LM_2]','Transition-Re log10 RMS','CMz','Moment coefficient')]
    for label,color,style in [('none','#234f73','-o'),('venkat','#b76526','-s')]:
        if not (root/label/'history.csv').exists():continue
        rows=read_history(root/label/'history.csv');x=[v['Inner_Iter']+1 for v in rows]
        for row,(res,res_label,force,force_label) in enumerate(names):
            for col,key,ylabel in [(0,res,res_label),(1,force,force_label)]:
                ax=axes[row,col];ax.plot(x,[v[key] for v in rows],style,color=color,label=label,markersize=4)
                ax.set_ylabel(ylabel);ax.grid(alpha=.2)
    for ax in axes.flat:ax.set_xlabel('Updates from common native602 input');ax.legend()
    fig.suptitle('Scalar limiter NONE vs VENKATAKRISHNAN at fixed CFL200\n'
                 'Ten-update transient probe; changed scalar operator, no converged performance claim')
    fig.savefig(root/'paired_histories.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
