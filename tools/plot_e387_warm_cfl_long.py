"""Plot continuous matched histories and late wall norms without physical promotion."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(destination):
    root=Path(destination);report=json.loads((root/'comparison.json').read_text())
    fig,axes=plt.subplots(3,2,figsize=(11,10),layout='constrained')
    keys=['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]']
    for label in ['cfl2','cfl5']:
        rows=read_history(root/label/'history.csv');x=[r['Inner_Iter']+1 for r in rows]
        for ax,key in zip(axes.flat,keys):
            ax.plot(x,[r[key] for r in rows],label=label);ax.set_title(key);ax.set_xlabel('Completed branch updates')
            for boundary in [101,201]:ax.axvline(boundary,color='grey',lw=.7,ls=':')
            ax.grid(alpha=.25);ax.legend()
    fig.suptitle('Continuous matched-start CFL 2 vs 5: state 1409\nNumerical histories; physical accuracy remains unqualified')
    fig.savefig(root/'histories.png',dpi=150,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(11,4),layout='constrained')
    for ax,field in zip(axes,['Pressure_Coefficient','Skin_Friction_Coefficient','LM_gamma']):
        for label in ['cfl2','cfl5']:
            intervals=report['cases'][label]['wall_intervals']
            if intervals:
                ax.plot(list(intervals),[100*v['fields'][field]['relative_l2_change'] for v in intervals.values()],'-o',label=label)
        ax.set_title(field);ax.set_ylabel('Relative L2 change (%)');ax.set_xlabel('Completed-update endpoints');ax.grid(alpha=.25);ax.legend()
    fig.suptitle('Changes between retained wall fields\nObserved drift; no fitted wall-field acceptance threshold')
    fig.savefig(root/'wall_changes.png',dpi=150,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
