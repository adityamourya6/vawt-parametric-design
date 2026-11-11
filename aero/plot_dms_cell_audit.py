"""Plot frozen residual evidence with separate lines across the branch jump."""
import json
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def render(root):
    root=Path(root); rows=json.loads((root/'checked/summary.json').read_text())
    fig,axes=plt.subplots(2,1,figsize=(10,8),constrained_layout=True)
    for row in rows:
        data=json.loads((root/'checked'/(row['case']+'.json')).read_text())
        scan=data['dense_scan']; a=np.array([r['induction'] for r in scan]); residual=np.array([r['residual'] for r in scan])
        ax=axes[0] if row['category']=='closure_branch_gap' else axes[1]
        line,=ax.plot(a[a<=.7],residual[a<=.7],label=row['case'])
        ax.plot(a[a>.7],residual[a>.7],color=line.get_color())
    for ax in axes:
        ax.axhline(0,color='black',linewidth=1,label='Required balance: residual = 0')
        ax.axvline(.7,color='grey',linestyle=':',linewidth=1)
        ax.set(xlabel='Induction a',ylabel='Blade loading Ct − actuator closure Ct')
        ax.grid(alpha=.2); ax.legend(fontsize=8)
    axes[0].set(xlim=(.67,.73),ylim=(-.16,.16),title='Three failed cells: the piecewise jump skips zero')
    axes[1].set(xlim=(0,.95),title='Two failed cells: positive residual over the sampled search domain')
    fig.suptitle('DMS failed-cell audit — frozen inputs, no repaired performance released')
    fig.savefig(root/'residuals.png',dpi=160); plt.close(fig)


if __name__=='__main__': render(sys.argv[1])
