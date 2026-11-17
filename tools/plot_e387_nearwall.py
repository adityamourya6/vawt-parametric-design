"""First-layer diagnostics; do not label these as resolved BL profiles."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(root):
    root=Path(root);data=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(2,1,figsize=(9,7),sharex=True,layout='constrained')
    for side,color in [('upper','tab:blue'),('lower','tab:orange')]:
        samples=[s for s in data['station_samples'] if s['side']==side];x=[s['wall_xy'][0] for s in samples]
        axes[0].plot(x,[100*s['off_wall_tangent_velocity_over_freestream'] for s in samples],'o-',label=side,color=color)
        axes[1].plot(x,[s['exported_tangent_cf'] for s in samples],'-',label=side+' exported',color=color)
        axes[1].plot(x,[s['one_sided_cf_estimate'] for s in samples],'x',label=side+' one-sided estimate',color=color)
    axes[0].set_ylabel('First off-wall tangential speed (% of freestream)')
    axes[1].set_ylabel('Tangential skin-friction coefficient');axes[1].set_xlabel('Mesh wall x (reference length = 1)')
    for ax in axes:ax.grid(alpha=.25);ax.legend(fontsize=8)
    fig.suptitle('E387 saved unconverged state: lineage 1409\nMesh first-layer samples, not boundary-layer thickness or physical validation')
    fig.savefig(root/'first_layer.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
