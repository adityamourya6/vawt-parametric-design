"""Compare late regional state changes; no physical-error interpretation."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(destination):
    root=Path(destination);data=json.loads((root/'analysis.json').read_text())
    names=['near_airfoil','upstream','downstream','other'];x=np.arange(len(names))
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    for ax,field in zip(axes,['Velocity','LM_Re_t']):
        for i,label in enumerate(['cfl2','cfl5']):
            values=[data['cases'][label]['fields'][field]['regions'][name]['area_weighted']['relative_l2_change'] for name in names]
            ax.bar(x+(i-.5)*.35,[100*v if v is not None else np.nan for v in values],width=.35,label=label)
        ax.set_xticks(x,names,rotation=15);ax.set_ylabel('Area-weighted relative L2 change (%)')
        ax.set_title(field);ax.grid(axis='y',alpha=.25);ax.legend()
    fig.suptitle('Saved-state evolution over completed updates 201 to 301\nFixed diagnostic regions; not residuals, physical transient time or error versus truth')
    fig.savefig(root/'regional_changes.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
