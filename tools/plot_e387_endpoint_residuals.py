import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    if not r['all_raw_history_matches']:raise ValueError('Raw residual/history agreement required')
    keys=['Residual_Density','Residual_LM_intermittency','Residual_LM_RE_THETA_T']
    pairs=[(label,key) for key in keys for label in ['cfl2','cfl5']];x=np.arange(6)
    fig,axes=plt.subplots(2,1,figsize=(11,7),sharex=True,layout='constrained')
    for ax,norm,title in zip(axes,['raw_point','per_area_area_weighted'],['Raw residual: monitored point RMS contributions','Residual per nodal area: area-weighted diagnostic contributions']):
        bottom=np.zeros(6)
        for region in ['near_airfoil','upstream','downstream','other']:
            values=np.array([100*r['cases'][label]['residuals'][key]['alternative_norms'][norm]['regions'][region] for label,key in pairs])
            ax.bar(x,values,bottom=bottom,label=region);bottom+=values
        ax.set_ylim(0,105);ax.set_ylabel('Squared-norm share (%)');ax.set_title(title)
        ax.legend(loc='upper left',bbox_to_anchor=(1.01,1));ax.grid(axis='y',alpha=.2)
    axes[-1].set_xticks(x,['rho / 2','rho / 5','gamma / 2','gamma / 5','Re_theta / 2','Re_theta / 5'])
    axes[-1].set_xlabel('Residual field / source flow CFL')
    fig.suptitle('Isolated endpoint residual exports\nAlternative norms do not replace the convergence criteria')
    fig.savefig(root/'norm_localization.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
