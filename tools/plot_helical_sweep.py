"""Plot frozen parameter coverage and recorded geometric stage outcomes."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT/'output/helical_sweeps/20261105'


def main():
    summary = json.loads((STUDY/'results.json').read_text())
    bounds = json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())['parameters']
    keys = ['guide_radius_mm','total_twist_deg','twist_distribution','chord_scale','thickness_ratio_multiplier']
    rows = summary['cases']
    fig, (ax, gate) = plt.subplots(1, 2, figsize=(15, 6.8), gridspec_kw={'width_ratios':[1.15, 1.]})
    for index, row in enumerate(rows):
        values = [(row[k]-bounds[k]['bounds'][0])/(bounds[k]['bounds'][1]-bounds[k]['bounds'][0]) for k in keys]
        label = 'Default baseline' if index == 0 else f'C{index:02} (N={row["blade_count"]})'
        ax.plot(range(5), values, marker='o', markersize=4, color='black' if index == 0 else plt.cm.tab10(index-1),
                linewidth=2.3 if index == 0 else 1.15, linestyle='--' if index == 0 else '-', alpha=1. if index == 0 else .72, label=label)
    ax.set_xticks(range(5), ['Guide radius\n110–130 mm','Total twist\n90–150°','Distribution\n−0.4–0.4','Chord scale\n0.8–1.2','Thickness ratio\n0.8–1.2'])
    ax.set_ylim(-.04, 1.04)
    ax.set_ylabel('Position within approved input bounds')
    ax.set_title('Ten frozen samples span every continuous bound')
    ax.grid(alpha=.2)
    ax.legend(loc='upper center', bbox_to_anchor=(.5, -.16), ncol=3, fontsize=8, frameon=False)
    stages = [('native_blade_pass','native_blade'),('blade_gate_pass','blade_gate'),('rotor_pass','rotor'),('supports_pass','supports'),('coverage_pass','coverage')]
    matrix = np.full((len(rows),len(stages)), -1)
    for i, row in enumerate(rows):
        for j, (field, stage) in enumerate(stages):
            matrix[i,j] = 1 if row[field] else 0 if stage in row['stages'] else -1
    cmap = ListedColormap(['#e5e7eb','#d9534f','#3e9866'])
    gate.imshow(matrix, cmap=cmap, norm=BoundaryNorm([-1.5,-.5,.5,1.5],3), aspect='auto')
    gate.set_xticks(range(5), ['Native\nblade','Blade +\nradius gate','Blade\nreplication','Supported\nrotor','Sampled joint\ncoverage'])
    gate.set_yticks(range(len(rows)), ['Baseline']+[f'C{i:02} / N={r["blade_count"]}' for i,r in enumerate(rows[1:],1)])
    for i in range(len(rows)):
        for j in range(len(stages)):
            gate.text(j,i,{-1:'—',0:'Fail',1:'Pass'}[matrix[i,j]],ha='center',va='center',fontsize=9,color='white' if matrix[i,j]>=0 else '#555555')
    gate.set_title('Recorded pipeline outcomes')
    gate.legend(handles=[Patch(color='#3e9866',label='Pass'),Patch(color='#d9534f',label='Failed / rejected'),Patch(color='#e5e7eb',label='Not assessed')],
                loc='upper center',bbox_to_anchor=(.5,-.16),ncol=3,fontsize=8,frameon=False)
    fig.suptitle('Helical rotor bounds study — geometric evaluation',fontsize=15)
    fig.text(.5,.02,'Coupled inputs do not isolate failure causes. Native and sampled checks do not establish CFD or structural performance.',ha='center',fontsize=9)
    fig.subplots_adjust(bottom=.25,top=.88,wspace=.28,left=.07,right=.98)
    fig.savefig(STUDY/'overview.png',dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    main()
