import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text());pairs=r['pairs']
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    x=[p['pair'] for p in pairs]
    for label,key in [('LU-SGS','lu_seconds'),('ILU0','ilu_seconds')]:
        axes[0].plot(x,[p[key] for p in pairs],'-o',label=label)
    axes[0].set_ylabel('Wall seconds including import/output');axes[0].legend();axes[0].grid(alpha=.25)
    ratios=[p['ilu_seconds']/p['lu_seconds'] for p in pairs]
    axes[1].plot(x,ratios,'-o',color='#24557c');axes[1].axhline(.8,ls='--',color='#a9552b',label='20% reduction threshold')
    axes[1].axhline(1,ls=':',color='grey',label='Equal wall time')
    axes[1].set_ylabel('Paired ILU / LU-SGS wall-time ratio');axes[1].legend(fontsize=8);axes[1].grid(alpha=.25)
    for ax in axes:
        ax.set_xticks(x,['1: LU then ILU','2: ILU then LU','3: LU then ILU'][:len(x)]);ax.set_xlabel('Serial pair and execution order')
    fig.suptitle('Repeated ten-update preconditioner timing diagnostic\nThree AB/BA/AB pairs; partial order balance, no outer-convergence claim')
    fig.savefig(root/'timings.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
