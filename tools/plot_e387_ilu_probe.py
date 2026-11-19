import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    labels=[];seconds=[]
    for label,c in r['cases'].items():
        if c['parse_or_state_error']:continue
        rows=read_history(root/label/'history.csv')
        axes[0].plot([v['Inner_Iter']+1 for v in rows],[v['Linear_Solver_Iterations'] for v in rows],'-o',label=label)
        labels.append(label);seconds.append(c['seconds'])
    axes[0].set_xlabel('Completed branch updates');axes[0].set_ylabel('Flow linear iterations')
    axes[0].grid(alpha=.25);axes[0].legend()
    axes[1].bar(labels,seconds,color=['#24557c','#c47428'][:len(labels)])
    axes[1].set_ylabel('Wall seconds including import/output')
    for i,v in enumerate(seconds):axes[1].text(i,v,f'{v:.2f}',ha='center',va='bottom')
    axes[1].set_ylim(0,max(seconds,default=1)*1.15)
    fig.suptitle('Common-start10-update preconditioner diagnostic\nOne serial pair; no repeated timing or outer-convergence speedup claim')
    fig.savefig(root/'effort.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
