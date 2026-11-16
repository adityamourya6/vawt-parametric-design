from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.e387_acceleration import CONTROL
from aero.su2_backend import read_history


def plot(root):
    root=Path(root);fig,axes=plt.subplots(2,3,figsize=(13,7),layout='constrained')
    keys=['CD','rms[Rho]','rms[LM_2]']
    for path,cfl,label in [(CONTROL,1.,'Cached CFL1 control'),(root/'cfl2',2.,'CFL2 candidate')]:
        rows=read_history(path/'history.csv')
        n=[r['Inner_Iter']+1 for r in rows]
        for ax,key in zip(axes[0],keys):ax.plot(n,[r[key] for r in rows],label=label)
        chosen=[(i*cfl,r) for i,r in zip(n,rows) if i*cfl<=100]
        for ax,key in zip(axes[1],keys):ax.plot([i for i,r in chosen],[r[key] for i,r in chosen],label=label)
    for row in axes:
        for ax,title in zip(row,['Diagnostic drag','Density log10 RMS','Transition-Re log10 RMS']):
            ax.set_ylabel(title);ax.grid(alpha=.2)
    for ax in axes[0]:ax.set_xlabel('Continuation updates')
    for ax in axes[1]:ax.set_xlabel('Nominal sum(CFL), not physical time')
    axes[0,0].legend(fontsize=8)
    fig.suptitle('Measured E387: one fixed-CFL2 startup-acceleration candidate\nIdentical initial checkpoint; physics and convergence criteria unchanged')
    fig.savefig(root/'comparison.png',dpi=170);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
