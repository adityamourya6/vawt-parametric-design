import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    fig,axes=plt.subplots(3,2,figsize=(11,10),layout='constrained')
    for label,c in r['cases'].items():
        if c['parse_error']:continue
        rows=read_history(root/label/'history.csv');x=[v['Inner_Iter']+1 for v in rows]
        suffix='' if c['full_budget_completed'] else ' (stopped)'
        for ax,key in zip(axes.flat,['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]']):
            ax.plot(x,[v[key] for v in rows],label=label+suffix);ax.set_title(key);ax.set_xlabel('Completed branch updates');ax.grid(alpha=.25);ax.legend(fontsize=8)
            for boundary in [101,201]:ax.axvline(boundary,color='grey',ls=':',lw=.7)
    fig.suptitle('Continuous matched CFL 2 vs 20 from state 1733\nNumerical histories; no aerodynamic qualification implied')
    fig.savefig(root/'histories.png',dpi=150,bbox_inches='tight');plt.close(fig)
    if not any(c['wall_intervals'] for c in r['cases'].values()):return
    fig,axes=plt.subplots(1,3,figsize=(11,4),layout='constrained')
    for ax,field in zip(axes,['Pressure_Coefficient','Skin_Friction_Coefficient','LM_gamma']):
        for label,c in r['cases'].items():
            values=c['wall_intervals']
            if values:ax.plot(list(values),[100*v['fields'][field]['relative_l2_change'] for v in values.values()],'-o',label=label)
        ax.set_title(field);ax.set_ylabel('Relative L2 change (%)');ax.set_xlabel('Saved update endpoints');ax.grid(alpha=.25);ax.legend(fontsize=8)
    fig.suptitle('Measured changes between primary wall checkpoints\nObserved field evolution, not physical error or a fitted acceptance threshold')
    fig.savefig(root/'wall_changes.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
