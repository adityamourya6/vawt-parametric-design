"""Show both scalar models and full force histories for the shared-step test."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(root):
    root=Path(root);fig,axes=plt.subplots(2,3,figsize=(12,7),layout='constrained')
    for label,color in [('r1','tab:blue'),('r2','tab:orange')]:
        rows=read_history(root/label/'history.csv');x=[r['Inner_Iter'] for r in rows]
        for ax,key in zip(axes[0],['CL','CD','CMz']):ax.plot(x,[r[key] for r in rows],label=label,color=color,lw=1.1)
        axes[1,0].plot(x,[r['rms[Rho]'] for r in rows],label=label,color=color,lw=1.1)
        for ax,keys in [(axes[1,1],['rms[k]','rms[w]']),(axes[1,2],['rms[LM_1]','rms[LM_2]'])]:
            for key,style in zip(keys,['-','--']):ax.plot(x,[r[key] for r in rows],label=label+' '+key,color=color,ls=style,lw=1.1)
    axes[1,0].axhline(-13,color='black',ls=':',lw=.8)
    axes[1,2].axhline(-6,color='black',ls=':',lw=.8)
    for ax,title in zip(axes.flat,['CL, unqualified','CD, unqualified','CMz, unqualified','Density log10 RMS','SST log10 RMS','LM log10 RMS']):
        ax.set_title(title);ax.grid(alpha=.25);ax.set_xlabel('Branch pseudo-iteration');ax.legend(fontsize=7)
    fig.suptitle('Shared SST/LM step factor1 versus2: matched start\n100-update diagnostics; no qualified polar or physical-time comparison')
    fig.savefig(root/'comparison.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
