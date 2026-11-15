"""Plot the saved one-update residual export with near-body and downstream views."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from aero.su2_residual_hotspots import analyze,read_mesh
from aero.su2_wall_probe import read_surface


def plot(root):
    root=Path(root)
    analyze(root)
    points,fields=read_surface(root/'probe/flow.vtk')
    mesh,_,markers=read_mesh(root/'probe/ogrid_e387.su2')
    fig,axes=plt.subplots(2,2,figsize=(12,7),layout='constrained')
    for column,key in enumerate(['Residual_LM_intermittency','Residual_LM_RE_THETA_T']):
        values=np.log10(np.maximum(np.abs(fields[key]),1e-30));vmax=float(values.max())
        for row,limits in enumerate([(-.2,20.,-.3,1.),(-.05,1.2,-.1,.15)]):
            ax=axes[row,column];x0,x1,y0,y1=limits
            keep=(points[:,0]>x0)&(points[:,0]<x1)&(points[:,1]>y0)&(points[:,1]<y1)
            sc=ax.scatter(points[keep,0],points[keep,1],c=values[keep],s=2,
                          cmap='viridis',vmin=vmax-6,vmax=vmax,rasterized=True)
            ax.add_collection(LineCollection(mesh[markers['Airfoil']],colors='black',linewidths=.6))
            ax.set(xlim=(x0,x1),ylim=(y0,y1),xlabel='Mesh X',ylabel='Mesh Y')
            ax.set_title(key.replace('Residual_LM_','')+(' - downstream view' if row==0 else ' - near-body view'))
            fig.colorbar(sc,ax=ax,label='log10 absolute algebraic residual')
    fig.suptitle('E387 residual localization: one diagnostic update from WLS checkpoint\nCoordinates in original mesh units; not a converged flow or mesh qualification')
    fig.savefig(root/'residual_maps.png',dpi=180)
    plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
