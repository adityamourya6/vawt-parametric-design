import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    if not r['numerical_integrity_passed'] or not r['force_reconciliation_passed']:raise ValueError('Unreconciled replay cannot be plotted as attributed forces')
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained');d=r['drag_increment_decomposition'];x=np.arange(len(d))
    for offset,key,label,color in [(-.25,'pressure','Pressure','#244e73'),(0,'tangential_cf','Tangential Cf','#b76526'),(.25,'remainder','Unresolved remainder','#888888')]:
        axes[0].bar(x+offset,[v[key] for v in d],width=.24,label=label,color=color)
    axes[0].plot(x,[v['history_total'] for v in d],'ko',label='Total history change',ms=4)
    axes[0].set_xticks(x,[str(v['from'])+' to '+str(v['to']) for v in d]);axes[0].set_ylabel('Change in drag coefficient')
    axes[0].axhline(0,color='black',lw=.6);axes[0].legend(fontsize=8);axes[0].grid(axis='y',alpha=.2)
    with np.load(root/'wall_drag_contributions.npz',allow_pickle=False) as a:
        xy=a['wall_xy'];p=a['pressure_drag_2']-a['pressure_drag_1'];t=a['tangential_drag_2']-a['tangential_drag_1']
        axes[1].scatter(xy[:,0],p,s=5,label='Pressure',color='#244e73')
        axes[1].scatter(xy[:,0],t,s=5,label='Tangential Cf',color='#b76526')
    axes[1].set_xlabel('Wall x / chord');axes[1].set_ylabel('Nodal drag-contribution change, 604 to 605')
    axes[1].axhline(0,color='black',lw=.6);axes[1].legend(fontsize=8);axes[1].grid(alpha=.2)
    fig.suptitle('Four-snapshot unchanged CFL20 wall-force replay\nRemainder is not independently measured normal viscous traction')
    fig.savefig(root/'force_components.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
