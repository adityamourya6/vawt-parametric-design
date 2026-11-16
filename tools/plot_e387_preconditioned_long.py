"""Inspect force, nonlinear residual and inner-solve histories together."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import read_history


def plot(root):
    root=Path(root); rows=read_history(root/'run/history.csv')
    for tail,name in [(len(rows),'full_history.png'),(min(100,len(rows)),'final_window.png')]:
        selected=rows[-tail:]; x=list(range(len(rows)-tail+1,len(rows)+1))
        fig,axes=plt.subplots(4,1,figsize=(10,11),sharex=True,layout='constrained')
        for key in ['CL','CD','CMz']: axes[0].plot(x,[r[key] for r in selected],label=key,lw=1)
        for key in ['rms[Rho]','rms[LM_1]','rms[LM_2]']: axes[1].plot(x,[r[key] for r in selected],label=key,lw=1)
        axes[1].axhline(-13,color='grey',ls=':',label='Density limit -13')
        axes[1].axhline(-6,color='black',ls='--',label='Transition limit -6')
        for key in ['Linear_Solver_Iterations','LinSolIterTurb','LinSolIterTrans']: axes[2].plot(x,[r[key] for r in selected],label=key,lw=1)
        for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']: axes[3].plot(x,[r[key] for r in selected],label=key,lw=1)
        axes[3].axhline(-6,color='black',ls='--',label='Inner target -6')
        for ax,label in zip(axes,['Unqualified forces','Nonlinear log10 RMS','Inner iterations','Inner log10 relative residual']):
            ax.set_ylabel(label); ax.grid(alpha=.25); ax.legend(fontsize=7,loc='best',ncol=2)
            if len(rows)>=300:
                for boundary in [len(rows)-300+100.5,len(rows)-300+200.5]:
                    if x[0]<=boundary<=x[-1]: ax.axvline(boundary,color='grey',ls=':',lw=.7)
        axes[-1].set_xlabel('Completed updates in this branch (pseudo-time only)')
        fig.suptitle('E387: serial cap80 preconditioned continuation\n'+('Full history' if tail==len(rows) else 'Final100 samples; do not replace the three-window assessment'))
        fig.savefig(root/name,dpi=150); plt.close(fig)


if __name__=='__main__':
    import sys
    plot(sys.argv[1])
