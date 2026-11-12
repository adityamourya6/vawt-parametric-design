"""Plot actual baseline orientation and the archived XFOIL feasibility pilot."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from aero.section_qualification import SOURCE


def plot(root=Path('output/section_qualification/20261111')):
    result=json.loads((root/'summary.json').read_text());geometry=json.loads(SOURCE.read_text())
    shape=geometry['stations'][8]['shape'];xy=np.array(shape['coordinates'])
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    axes[0].plot(xy[:,0],xy[:,1],color='black');axes[0].set_aspect('equal')
    axes[0].set_ylim(-.16,.22)
    axes[0].annotate('Assumed rounded LE',xy=(0,0),xytext=(.05,.85),textcoords='axes fraction',fontsize=10,arrowprops={'arrowstyle':'->'})
    axes[0].annotate('Sharp anchor TE',xy=(1,0),xytext=(.6,.1),textcoords='axes fraction',fontsize=10,arrowprops={'arrowstyle':'->'})
    axes[0].set_xlabel('Normalized LE-to-TE coordinate');axes[0].set_ylabel('Normalized section height')
    axes[0].set_title('Actual baseline midspan section')
    for i,pilot in enumerate(result['pilots']):
        for sample in pilot['samples']:
            good=sample['status']=='converged'
            axes[1].scatter(sample['alpha_deg'],i,marker='o' if good else 'x',s=70,color='tab:green' if good else 'tab:red')
    axes[1].set_yticks([0,1],['160 panels','240 panels']);axes[1].set_ylim(-.5,1.5)
    axes[1].set_xlabel('Requested incidence (degrees)');axes[1].grid(True,alpha=.25)
    axes[1].set_title('Green: saved convergence; red: failed\nRe=100,000, Ncrit=9, free transition')
    fig.suptitle('Actual-section feasibility diagnostic — no aerodynamic qualification',fontsize=12)
    fig.savefig(root/'qualification.png',dpi=170);plt.close(fig)


if __name__=='__main__':plot()
