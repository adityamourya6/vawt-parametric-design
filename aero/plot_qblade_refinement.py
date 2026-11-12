"""Plot archived numerical refinement without rerunning the solver."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.qblade_refinement import OUTPUT, TSRS


def plot(root=OUTPUT):
    data=json.loads((root/'summary.json').read_text())
    fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
    for tsr in TSRS:
        rows=[r for r in data['rows'] if r['tsr']==tsr and r['cp'] is not None]
        axes[0].plot([r['azimuth_cells'] for r in rows],[r['cp'] for r in rows],'o-',label=f'TSR {tsr:g}')
        axes[1].plot([r['azimuth_cells'] for r in rows[1:]],
            [r['successive_cp_change_percent'] for r in rows[1:]],'o-',label=f'TSR {tsr:g}')
    axes[0].set_ylabel('Power coefficient Cp')
    axes[1].set_ylabel('Successive Cp change (%)')
    axes[1].set_yscale('log')
    axes[1].axhline(data['successive_cp_screen_percent'],color='black',ls='--',label='0.5% numerical screen')
    for ax in axes:
        ax.set_xscale('log',base=2);ax.set_xlabel('Azimuthal cells per revolution')
        ax.grid(True,alpha=.25);ax.legend(fontsize=8)
    fig.suptitle('Constrained QBlade compatibility fixture: numerical refinement\nNot aerodynamic validation',fontsize=12)
    fig.savefig(root/'refinement.png',dpi=170)
    plt.close(fig)


if __name__=='__main__':plot()
