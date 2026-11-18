import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text());c=r['cases']['limit02']
    names=['near_airfoil','upstream','downstream','other','wall_nodes'];q=np.array([c['dt_quantiles'][n] for n in names]);x=np.arange(len(names))
    fig,axes=plt.subplots(1,2,figsize=(12,4.7),layout='constrained')
    axes[0].errorbar(x,q[:,2],yerr=np.array([q[:,2]-q[:,0],q[:,4]-q[:,2]]),fmt='o',capsize=5)
    axes[0].set_yscale('log');axes[0].set_xticks(x,names,rotation=20)
    axes[0].set_ylabel('Local flow pseudo-time (nondimensional)');axes[0].set_title('Point medians and min/max ranges, flow CFL 2')
    samples=r['first_layer_observations']['samples'];x=np.arange(len(samples))
    for label in ['earlier1409','source1730','endpoint1733']:
        axes[1].plot(x,[100*s['tangent_velocity_over_freestream'][label] for s in samples],'-o',label=label)
    axes[1].set_xticks(x,[str(s['target_x_fraction'])+' '+s['side'][0].upper() for s in samples],rotation=20)
    axes[1].set_ylabel('Tangential velocity / freestream (%)');axes[1].set_title('Matched first-layer node observations');axes[1].legend(fontsize=8)
    for ax in axes:ax.grid(alpha=.25)
    fig.suptitle('Update limits 0.2 and 1.0: identical three-update histories and endpoints\nPseudo-time is not physical time; nodal samples are not full boundary-layer profiles')
    fig.savefig(root/'diagnostics.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
