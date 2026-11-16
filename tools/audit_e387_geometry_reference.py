"""Replay nominal-coordinate overlay; deliberately does not fit a chord/frame."""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from aero.su2_backend import binary_hash
from aero.su2_residual_hotspots import read_mesh

REFERENCE = Path('references/aero/e387_nasa_tm4062')
MESH = Path('output/su2_linear_effort/20261115/surface_stabilization/interval/ogrid_e387.su2')
ROOT = Path('output/su2_geometry_reference/20261115')


def audit():
    ROOT.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader((REFERENCE/'geometry_table1.csv').open()))
    points, _, markers = read_mesh(MESH)
    contour = points[np.unique(markers['Airfoil'])]
    result = {'mesh_sha256': binary_hash(MESH),
              'table_sha256': binary_hash(REFERENCE/'geometry_table1.csv'),
              'reference_rows': len(rows), 'mesh_boundary_points': len(contour),
              'mesh_boundary_coordinate_min': contour.min(axis=0).tolist(),
              'mesh_boundary_coordinate_max': contour.max(axis=0).tolist(),
              'nasa_design_te_gap_over_c': .00166,
              'nasa_measured_te_gap_over_c_at_table_span': .00245,
              'chord_or_frame_fitted': False, 'geometry_match_accepted': False,
              'aerodynamic_validated': False,
              'limits': 'Nominal-coordinate overlay only. Mesh X extent is not proven geometric chord; no scaling/Reynolds correction authorized by this audit.'}
    fig, ax = plt.subplots(figsize=(11, 4), layout='constrained')
    ax.scatter(contour[:, 0], contour[:, 1], s=5, color='black', label='SU2 mesh (raw coordinates)')
    for surface in ['upper', 'lower']:
        subset = [r for r in rows if r['surface'] == surface]
        x = [float(r['x_over_c']) for r in subset]
        for field, marker, color, label in [('z_design_over_c', 'o', 'tab:blue', 'NASA design'),
                                           ('z_measured_over_c', 'x', 'tab:orange', 'NASA measured')]:
            ax.scatter(x, [float(r[field]) for r in subset], s=20, marker=marker,
                       color=color, label=label if surface == 'upper' else None)
    ax.set(xlabel='Mesh X / NASA x/c (nominal overlay; no fitted registration)',
           ylabel='Mesh Y / NASA z/c', title='E387 geometry reference: distinct design and measured contours')
    ax.set_aspect('equal'); ax.grid(alpha=.2); ax.legend(fontsize=8)
    fig.savefig(ROOT/'nominal_overlay.png', dpi=180); plt.close(fig)
    (ROOT/'audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    audit()
