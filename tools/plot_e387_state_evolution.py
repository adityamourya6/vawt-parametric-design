import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(root):
    root=Path(root);report=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained')
    regions=list(report['region_counts']);x=np.arange(len(regions));width=.23
    for j,key in enumerate(['Velocity','LM_gamma','LM_Re_t']):
        values=[100*report['state_changes'][key]['regions'][r]['area_weighted']['relative_l2_change'] for r in regions]
        axes[0].bar(x+(j-1)*width,values,width,label=key)
    axes[0].set_xticks(x,[r.replace('_',' ') for r in regions],rotation=20)
    axes[0].set_ylabel('Area-weighted relative L2 state change (%)')
    axes[0].set_title('Saved states301 ->401, same mesh/conditions')
    keys=['Pressure_Coefficient','Skin_Friction_Coefficient','LM_gamma','Y_Plus']
    values=[100*report['wall_changes']['fields'][k]['relative_l2_change'] for k in keys]
    axes[1].bar(np.arange(4),values,color='tab:orange')
    axes[1].set_xticks(np.arange(4),['Wall Cp','Wall Cf vector','Wall gamma','Wall y+'],rotation=20)
    axes[1].set(ylabel='Point-weighted relative L2 wall change (%)',title='Same exported wall points')
    for ax in axes:ax.grid(axis='y',alpha=.2)
    handles,labels=axes[0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncols=3,fontsize=9)
    fig.suptitle('Measured E387: substantial state evolution remains\nChanges between unqualified pseudo-iteration states; not error against experiment')
    fig.savefig(root/'state_changes.png',dpi=170);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
