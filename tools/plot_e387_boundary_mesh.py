"""Inspect pilot topology and identify low-corner-quality cells visually."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from aero.e387_boundary_mesh import read_su2


def plot(root):
    root = Path(root); points, cells, markers = read_su2(root/'mesh.su2')
    polygons = [points[ids] for ids in cells]
    edge_set = {tuple(sorted((int(a), int(b)))) for ids in cells for a,b in zip(ids, np.roll(ids,-1))}
    segments = points[np.array(list(edge_set))]
    quality = []
    for q in polygons:
        f = np.roll(q,-1,axis=0)-q; b = np.roll(q,1,axis=0)-q
        sign = np.sign(np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]))
        quality.append(np.min(sign*(f[:,0]*b[:,1]-f[:,1]*b[:,0])/(np.linalg.norm(f,axis=1)*np.linalg.norm(b,axis=1))))
    fig, axes = plt.subplots(1,3,figsize=(14,4.5),layout='constrained',gridspec_kw={'width_ratios':[2,1,1]})
    windows = [(-.03,1.04,-.04,.11),(-.025,.025,-.025,.025),(.98,1.03,-.03,.03)]
    titles = ['Wall and layer transition (vertical scale enlarged)', 'Nose detail', 'Finite cap and wake-side layers']
    low = [q for q,v in zip(polygons,quality) if v<.1]
    for ax, (xmin,xmax,ymin,ymax), title in zip(axes,windows,titles):
        keep = ((segments[:,:,0].min(axis=1)<=xmax)&(segments[:,:,0].max(axis=1)>=xmin)&
                (segments[:,:,1].min(axis=1)<=ymax)&(segments[:,:,1].max(axis=1)>=ymin))
        ax.add_collection(LineCollection(segments[keep],colors='0.3',linewidths=.2))
        if low:
            ax.add_collection(PolyCollection(low,facecolors='tab:red',alpha=.8,edgecolors='red',linewidths=.3))
        ax.add_collection(LineCollection(points[markers['Airfoil']],colors='tab:blue',linewidths=.7))
        ax.set(xlim=(xmin,xmax),ylim=(ymin,ymax),xlabel='x/c',ylabel='z/c',title=title)
    fig.suptitle(f'{root.name}: boundary-layer mesh; cells below development corner-quality target shown in red')
    fig.savefig(root/'mesh_inspection.png',dpi=180); plt.close(fig)


if __name__ == '__main__':
    import sys
    plot(sys.argv[1])
