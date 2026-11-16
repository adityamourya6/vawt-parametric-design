import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(root):
    root=Path(root);report=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(1,3,figsize=(13,4.8),layout='constrained')
    regions=['near_airfoil','upstream','downstream','other'];x=np.arange(4);width=.24
    for ax,(key,field) in zip(axes,report['residuals'].items()):
        for j,(name,label) in enumerate([('raw_point','Raw R squared'),('per_area_point','Point-weighted (R/A) squared'),('per_area_area_weighted','Area-weighted (R/A) squared')]):
            ax.bar(x+(j-1)*width,[100*field[name]['regions'][k] for k in regions],width,label=label)
        ax.set_xticks(x,['Near foil','Upstream','Downstream','Other'],rotation=25)
        ax.set(ylim=(0,105),ylabel='Share of corresponding squared norm (%)',title=key.replace('Residual_',''))
        ax.grid(axis='y',alpha=.2)
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncols=3,fontsize=8)
    fig.suptitle('Measured E387: residual localization depends on the norm\nAdditional area-normalized diagnostics; original convergence criteria unchanged')
    fig.savefig(root/'norm_comparison.png',dpi=170);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
