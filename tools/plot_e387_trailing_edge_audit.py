import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.e387_trailing_edge_audit import LONG
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text());rows=read_history(LONG)
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for col,(key,label) in enumerate([('rms[Rho]','Density log10 RMS'),('CD','Drag coefficient')]):
        y=np.array([v[key] for v in rows[-100:]]);axes[0,col].plot(np.arange(503,603),y,color='#244e73')
        axes[0,col].set_title('Last 100 uninterrupted updates');axes[0,col].set_ylabel(label)
        y=y[-10:];n=np.arange(10);x=np.c_[np.ones(10),n];e=y-x@np.linalg.lstsq(x,y,rcond=None)[0]
        z=(-1.)**n;z-=x@np.linalg.lstsq(x,z,rcond=None)[0]
        amplitude=r['temporal']['continuous_last10'][key]['signed_alternating_amplitude']
        axes[1,col].plot(np.arange(593,603),e,'o-',color='#244e73',label='Linear-detrended data')
        axes[1,col].plot(np.arange(593,603),amplitude*z,'--',color='#b76526',label='Fitted alternating term')
        axes[1,col].set_title('Last 10 uninterrupted updates');axes[1,col].set_ylabel(label+' after detrending');axes[1,col].legend(fontsize=8)
    for ax in axes.flat:ax.set_xlabel('Completed solver-update lineage');ax.grid(alpha=.2)
    fig.suptitle('Slow drift and short-window alternation coexist\nSteady pseudo-iterations; no physical oscillation frequency inferred')
    fig.savefig(root/'temporal_scales.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
