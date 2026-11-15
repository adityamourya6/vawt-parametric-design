"""Dimensionless comparisons for the saved finite regional-evolution interval."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(root):
    root=Path(root);report=json.loads((root/'comparison.json').read_text())
    regions=list(report['regions']);x=np.arange(len(regions));width=.24
    fig,axes=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
    for j,(residual,state,label) in enumerate([
        ('Residual_Density','Density','Density'),
        ('Residual_LM_intermittency','LM_gamma','Intermittency'),
        ('Residual_LM_RE_THETA_T','LM_Re_t','Transition Reynolds')]):
        shift=(j-1)*width
        ratios=[report['regions'][k]['residual_rms'][residual]['final_over_initial'] for k in regions]
        changes=[100*report['regions'][k]['state_relative_l2_change'][state] for k in regions]
        axes[0].bar(x+shift,ratios,width,label=label)
        axes[1].bar(x+shift,changes,width,label=label)
    for ax in axes:
        ax.set_xticks(x,[k.replace('_',' ') for k in regions]);ax.grid(axis='y',alpha=.25)
    axes[0].axhline(1,color='black',ls=':',lw=1)
    axes[0].set_ylabel('Final / initial regional residual RMS')
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncols=3,fontsize=9)
    axes[1].set_yscale('log');axes[1].set_ylabel('Regional state L2 change (%)')
    fig.suptitle('E387: regional evolution across 100 fixed-step updates\nUnweighted diagnostic regions; not error against an exact solution')
    fig.savefig(root/'regional_comparison.png',dpi=180,bbox_inches='tight')
    plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
