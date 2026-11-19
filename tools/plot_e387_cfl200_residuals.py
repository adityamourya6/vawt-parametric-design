import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.collections import LineCollection
from aero.su2_backend import binary_hash
from aero.e387_hybrid_residuals import RESIDUALS
from aero.e387_boundary_mesh import read_su2


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    if not r['localization_verified']:raise ValueError('Verified same-probe residual normalization required')
    if binary_hash(root/'residual_fields.npz')!=r['diagnostic_arrays_sha256']:raise ValueError('Derived arrays changed')
    keys=[field for field,_ in RESIDUALS];names=['density','intermittency','transition-Re']
    fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True,layout='constrained')
    colors=['#24557c','#9db5c6','#cf8a45','#a6a6a6']
    for ax,norm,title in zip(axes,['raw_point','per_area_area_weighted'],['Raw monitored point-RMS squared contributions','Area-weighted residual-per-area diagnostic contributions']):
        bottom=np.zeros(3)
        for region,color in zip(['near_airfoil','upstream','downstream','other'],colors):
            values=np.array([100*r['residuals'][k]['alternative_norms'][norm]['regions'][region] for k in keys])
            ax.bar(np.arange(3),values,bottom=bottom,color=color,label=region.replace('_',' '));bottom+=values
        ax.set_title(title);ax.set_ylabel('Squared-norm share (%)');ax.set_ylim(0,100)
        ax.grid(axis='y',alpha=.2);ax.legend(loc='upper left',bbox_to_anchor=(1.01,1))
    axes[-1].set_xticks(np.arange(3),names)
    fig.suptitle('CFL200 isolated diagnostic-update residual localization\nAlternative norms do not replace convergence gates or measure physical error')
    fig.savefig(root/'regional_shares.png',dpi=150);plt.close(fig)
    with np.load(root/'residual_fields.npz',allow_pickle=False) as a:
        xy=a['xy'];wall=a['wall_xy'];wall=np.vstack([wall,wall[0]])
        fig,axes=plt.subplots(3,2,figsize=(12,10),layout='constrained')
        for i,(key,name) in enumerate(zip(keys,names)):
            values=abs(a[key]);high=float(np.log10(values.max()));low=high-8
            plotted=np.log10(np.maximum(values,10**low));near=a['mask_near_airfoil']
            for j,mask in enumerate([np.ones(len(xy),bool),near]):
                ax=axes[i,j]
                sc=ax.scatter(xy[mask,0],xy[mask,1],c=plotted[mask],s=1.2,cmap='viridis',vmin=low,vmax=high,rasterized=True)
                ax.plot(wall[:,0],wall[:,1],color='black',lw=.7);ax.set_aspect('equal')
                ax.set_title(name+(' / full domain' if j==0 else ' / near airfoil'))
                ax.set_xlabel('x / chord');ax.set_ylabel('y / chord')
                if j==1:ax.set_xlim(-.2,1.2);ax.set_ylim(-.25,.25)
                else:
                    ax.add_patch(Rectangle((-.2,-.25),1.4,.5,fill=False,edgecolor='black',lw=.7))
                    top=r['residuals'][key]['top_raw_points'][0]['xy'];ax.plot(*top,'kx',ms=6)
            fig.colorbar(sc,ax=list(axes[i]),shrink=.8,label='log10 |stored residual|')
        fig.suptitle('Residual fields from one isolated update starting at lineage602\nCommon row color scale clipped eight decades below field maximum; norms use all values')
        fig.savefig(root/'spatial_residuals.png',dpi=150);plt.close(fig)
        peak=np.array(r['residuals']['Residual_Density']['top_raw_points'][0]['xy'])
        low_xy=peak-.012;high_xy=peak+.012
        mesh,cells,_=read_su2(root/'probe/mesh.su2');segments=[]
        for size in [3,4]:
            ids=np.array([cell for cell in cells if len(cell)==size],int);polygons=mesh[ids]
            selected=np.all(polygons.max(axis=1)>=low_xy,axis=1)&np.all(polygons.min(axis=1)<=high_xy,axis=1)
            local=polygons[selected]
            segments.extend(np.stack([local,np.roll(local,-1,axis=1)],axis=2).reshape(-1,2,2))
        mask=np.all(xy>=low_xy,axis=1)&np.all(xy<=high_xy,axis=1)
        values=abs(a['Residual_Density']);high=float(np.log10(values.max()));low=high-8
        fig,ax=plt.subplots(figsize=(8,6),layout='constrained')
        ax.add_collection(LineCollection(segments,colors='#aaaaaa',linewidths=.35,alpha=.6))
        sc=ax.scatter(xy[mask,0],xy[mask,1],c=np.log10(np.maximum(values[mask],10**low)),s=7,cmap='viridis',vmin=low,vmax=high)
        ax.plot(wall[:,0],wall[:,1],color='black',lw=1)
        top=np.array([p['xy'] for p in r['residuals']['Residual_Density']['top_raw_points']])
        ax.scatter(top[:,0],top[:,1],facecolors='none',edgecolors='black',s=35,label='Ten largest raw density residuals')
        ax.set_xlim(low_xy[0],high_xy[0]);ax.set_ylim(low_xy[1],high_xy[1]);ax.set_aspect('equal')
        ax.set_xlabel('x / chord');ax.set_ylabel('y / chord');ax.legend(fontsize=8)
        fig.colorbar(sc,ax=ax,label='log10 |stored density residual|')
        ax.set_title('Exploratory density-hotspot mesh view near trailing edge\nCell shape and localization do not establish a cause')
        fig.savefig(root/'density_peak_mesh.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
