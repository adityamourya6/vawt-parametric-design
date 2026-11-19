import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.e387_developed_cfl_probe import CONTROL
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for folder,label,color in [(CONTROL,'CFL200 cached control','#244e73'),(root/'cfl20','CFL20 candidate','#b76526')]:
        rows=read_history(folder/'history.csv');n=np.arange(len(rows));x=np.c_[np.ones(len(n)),n]
        for col,(key,name) in enumerate([('rms[Rho]','Density log10 RMS'),('CD','Drag coefficient')]):
            y=np.array([v[key] for v in rows]);e=y-x@np.linalg.lstsq(x,y,rcond=None)[0]
            axes[0,col].plot(n+1,y,'o-',color=color,label=label,markersize=4)
            axes[1,col].plot(n+1,e,'o-',color=color,label=label,markersize=4)
            axes[0,col].set_ylabel(name);axes[1,col].set_ylabel(name+' after linear detrending')
    for ax in axes.flat:ax.set_xlabel('Updates from common native602');ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Developed-state CFL20/200 discriminator, identical spatial operator\n'
                 'Short pseudo-time trajectories; linear detrending can retain curved startup drift')
    fig.savefig(root/'paired_histories.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
