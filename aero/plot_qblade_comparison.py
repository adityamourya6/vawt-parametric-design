"""Render native exported diagnostics; no validation acceptance implied."""
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.qblade_reference import read_graph


def render(root):
    root=Path(root);data=json.loads((root/'comparison.json').read_text())
    fig,axes=plt.subplots(3,1,figsize=(10,10),constrained_layout=True)
    cp=data['qblade_reported_cp']
    axes[0].plot([r[0] for r in cp],[r[1] for r in cp],'o-',label='QBlade reported; qualification pending')
    for row in data['python_replay']:
        if row['cp'] is not None:
            axes[0].scatter(row['tsr'],row['cp'],label=row['case'])
    axes[0].set(xlabel='TSR',ylabel='Reported Cp',title='Matched geometry/operating inputs and polar file; different methods remain')
    axes[0].legend(fontsize=8)
    for filename,ax,label in [('induction.txt',axes[1],'Plotted a = 1 − U/U∞'),('iterations.txt',axes[2],'Iteration count')]:
        for index,curve in enumerate(read_graph(root/filename)['curves']):
            ax.plot(curve[:,0],curve[:,1],label=f'export curve {index}')
        ax.set(xlabel='Native azimuth label (degrees)',ylabel=label)
        ax.legend(fontsize=8)
    axes[2].axhline(500,color='red',linestyle='--',label='Configured iteration limit')
    axes[2].set_title('Two exported curves contain six samples each at the iteration ceiling')
    for ax in axes:ax.grid(alpha=.2)
    fig.suptitle('First native QBlade comparison — not an aerodynamic validation pass')
    fig.savefig(root/'comparison.png',dpi=160);plt.close(fig)


if __name__=='__main__':render(sys.argv[1])
