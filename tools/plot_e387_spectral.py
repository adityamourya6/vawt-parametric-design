import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text());f=np.load(root/'spectral_fields.npz',allow_pickle=False)
    fig,axes=plt.subplots(1,2,figsize=(12,4.7),layout='constrained')
    error=np.sort(f['relative_error']);axes[0].semilogx(error,100*np.arange(1,len(error)+1)/len(error),label='All mesh nodes')
    axes[0].axvline(r['agreement_tolerance'],color='tab:red',ls='--',label='Declared reconstruction tolerance')
    axes[0].set_xlabel('Relative difference from exported local dt');axes[0].set_ylabel('Cumulative nodes (%)');axes[0].set_title('Runtime consistency check');axes[0].legend(fontsize=8)
    names=['near_airfoil','upstream','downstream','other','wall_nodes'];q=np.array([r['regions'][n]['viscous_over_convective_dt_quantiles'] for n in names]);x=np.arange(len(names))
    axes[1].errorbar(x,q[:,2],yerr=[q[:,2]-q[:,0],q[:,4]-q[:,2]],fmt='o',capsize=4)
    axes[1].axhline(1,color='grey',ls='--',label='Equal candidate steps')
    axes[1].set_yscale('log');axes[1].set_xticks(x,['Near airfoil','Upstream','Downstream','Other','Wall'],rotation=20)
    axes[1].set_ylabel('Viscous dt / convective dt');axes[1].set_title('Node medians and min/max ranges');axes[1].legend(fontsize=8)
    for ax in axes:ax.grid(alpha=.25)
    fig.suptitle('Local pseudo-time reconstruction: acoustic/convective branch selected\nSaved E387 diagnostic; this classification does not establish a convergence cause or physical accuracy')
    fig.savefig(root/'spectral_diagnostics.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
