from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_wall_probe import read_surface
from aero.e387_boundary_mesh import read_su2, boundary_loop


def plot(root):
    root = Path(root); points,fields = read_surface(root/'probe/flow.vtk')
    mesh,cells,markers = read_su2(root/'probe/mesh.su2')
    wall = boundary_loop(mesh,markers['Airfoil']); wall = np.vstack([wall,wall[0]])
    fig,axes = plt.subplots(2,2,figsize=(11,9),layout='constrained')
    for row,key in enumerate(['Residual_Density','Residual_LM_RE_THETA_T']):
        values = np.log10(np.maximum(abs(fields[key]),1e-30))
        maximum = float(values.max()); minimum = maximum-6
        for column in [0,1]:
            ax = axes[row,column]
            if column == 0:
                mask = np.ones(len(points),bool)
                ax.set(xlim=(-31,32),ylim=(-31,31),title='Full domain')
                ax.set_aspect('equal')
            else:
                mask = (points[:,0]>-.2)&(points[:,0]<1.2)&(abs(points[:,1])<.25)
                ax.set(xlim=(-.2,1.2),ylim=(-.25,.25),title='Near airfoil (vertical scale enlarged)')
            shown = ax.scatter(points[mask,0],points[mask,1],c=values[mask],s=2,vmin=minimum,vmax=maximum,cmap='viridis',rasterized=True)
            ax.plot(wall[:,0],wall[:,1],color='black',lw=.6)
            ax.set(xlabel='Nominal x/c',ylabel='Nominal y/c')
            fig.colorbar(shown,ax=ax,label='log10 |'+key.replace('Residual_','')+'|',shrink=.8)
    fig.suptitle('Measured E387: pointwise algebraic residuals at diagnostic update402\nPoint colors/localization only; no cell-volume weighting or physical-error interpretation')
    fig.savefig(root/'residual_maps.png',dpi=170);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
