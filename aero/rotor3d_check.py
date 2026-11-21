"""Independent check of a lofted rotor STEP: blade volumes from a tetrahedral mesh.

OCC getMass proved unreliable on these spline-bounded solids (a straight extrusion of a section of known area
reported 9% too little), and a surface divergence sum failed on multi-face blades, so volumes are summed over
tetrahedra instead.
Usage: python -m aero.rotor3d_check <file.step> <expected_volume_per_blade_m3>
"""
import json
import sys

import numpy as np

from aero.su2_rotor2d import GMSH_DIR


def tet_volumes(step, size=.004):
    sys.path.insert(0, str(GMSH_DIR))
    import gmsh
    gmsh.initialize(['chk', '-nopopup'])
    try:
        gmsh.option.setNumber('General.Terminal', 0)
        gmsh.model.occ.importShapes(str(step)); gmsh.model.occ.synchronize()
        gmsh.option.setNumber('Mesh.MeshSizeMax', size)
        gmsh.model.mesh.generate(3)
        tags, coords, _ = gmsh.model.mesh.getNodes()
        X = coords.reshape(-1, 3); idx = {t: i for i, t in enumerate(tags)}
        out = []
        for _, v in gmsh.model.getEntities(3):
            et, _, nodes = gmsh.model.mesh.getElements(3, v)
            tot = 0.
            for typ, nd in zip(et, nodes):
                if typ == 4:
                    T = X[[idx[k] for k in nd]].reshape(-1, 4, 3)
                    a, b, c = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0], T[:, 3]-T[:, 0]
                    tot += abs(np.einsum('ij,ij->i', a, np.cross(b, c))).sum()/6
            out.append(float(tot))
        return out
    finally:
        gmsh.finalize()


if __name__ == '__main__':
    v = tet_volumes(sys.argv[1])
    exp = float(sys.argv[2])
    print(json.dumps({'tet_volumes_m3': v, 'expected_per_blade_m3': exp, 'ratios': [x/exp for x in v]}))
