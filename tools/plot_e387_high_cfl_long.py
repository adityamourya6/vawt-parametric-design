import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);r=json.loads((root/'analysis.json').read_text())
    if r['history_error']:return
    rows=read_history(root/'run/history.csv');x=[v['Inner_Iter']+1 for v in rows]
    fig,axes=plt.subplots(3,2,figsize=(11,10),layout='constrained')
    for ax,key in zip(axes.flat,['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]']):
        ax.plot(x,[v[key] for v in rows],color='#24557c');ax.set_title(key);ax.grid(alpha=.25)
        ax.set_xlabel('Completed branch updates')
        for edge in [101,201]:ax.axvline(edge,color='grey',ls=':',lw=.8)
    suffix='' if r['full_budget_completed'] else ' (stopped)'
    fig.suptitle('Continuous CFL200/cap200 trial from fresh301 state'+suffix+'\nNumerical stationarity experiment; no physical-time or accuracy claim')
    fig.savefig(root/'histories.png',dpi=150);plt.close(fig)
    if len(rows)>=100:
        fig,axes=plt.subplots(1,3,figsize=(11,4),layout='constrained');late=rows[-100:]
        for ax,key in zip(axes,['CL','CD','CMz']):
            ax.plot([v['Inner_Iter']+1 for v in late],[v[key] for v in late]);ax.set_title(key)
            ax.grid(alpha=.25);ax.set_xlabel('Completed branch updates')
        fig.suptitle('Last100 recorded force histories\nFull history retained separately; not aerodynamic qualification')
        fig.savefig(root/'late_forces.png',dpi=150);plt.close(fig)
    if r['wall_intervals']:
        fig,axes=plt.subplots(1,3,figsize=(11,4),layout='constrained');wall=r['wall_intervals']
        for ax,key in zip(axes,['Pressure_Coefficient','Skin_Friction_Coefficient','LM_gamma']):
            ax.plot(list(wall),[100*v['fields'][key]['relative_l2_change'] for v in wall.values()],'-o')
            ax.set_title(key);ax.set_ylabel('Pointwise relative L2 change (%)');ax.grid(alpha=.25)
            ax.set_xlabel('Saved branch-update endpoints')
        fig.suptitle('Measured wall-field evolution\nObserved changes, not physical error or a fitted acceptance threshold')
        fig.savefig(root/'wall_changes.png',dpi=150);plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
