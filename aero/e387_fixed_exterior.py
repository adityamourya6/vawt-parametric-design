"""Redistribute original mesh vertices within a closed trailing-edge cavity."""
import argparse
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, diags, eye, hstack, vstack

from aero.e387_boundary_mesh import boundary_loop, inspect_mesh, read_su2
from aero.e387_fan_gradation import BASE, BOX, adjacent_area_ratios
from aero.e387_vertex_feasibility import area, edges
from aero.e387_triangle_patch import archive_variant, scaled_corner

SOURCE_SHA = "cb35531810d270d07ee429411e2bb5bd67ac6cc97d470476c2e77193840cbdcc"
CAVITY = [.995, 1.009, .0025, .011]


def inside(xy, box):
    x, y = np.asarray(xy).T
    return (x >= box[0]) & (x <= box[1]) & (y >= box[2]) & (y <= box[3])


def select_cavity(p, cells):
    selected = []
    for size in (3, 4):
        idx = np.array([i for i, cell in enumerate(cells) if len(cell) == size], dtype=int)
        if not len(idx):
            continue
        ids = np.asarray([cells[i] for i in idx])
        selected.extend(idx[inside(p[ids].mean(axis=1), CAVITY)].tolist())
    local = [cells[i] for i in sorted(selected)]
    parents = defaultdict(list)
    for i, cell in enumerate(local):
        for edge in edges(cell):
            parents[edge].append(i)
    rim = [edge for edge, pair in parents.items() if len(pair) == 1]
    boundary_loop(p, rim)
    seam = {n for edge in rim for n in edge}
    all_nodes = {n for cell in local for n in cell}
    if len(all_nodes) - len(parents) + len(local) != 1:
        raise ValueError("Cavity is not a disk")
    exterior = set(range(len(cells))) - set(selected)
    free = sorted(all_nodes - seam)
    shared = set(free)
    if any(not shared.isdisjoint(cells[i]) for i in exterior):
        raise ValueError("Movable vertex touches the exterior")
    # Include the outer parent at each seam edge in the size constraints.
    for i in sorted(exterior):
        if seam.isdisjoint(cells[i]):
            continue
        attached = [e for e in edges(cells[i]) if e in parents]
        if attached:
            for e in attached:
                parents[e].append(len(local))
            local.append(cells[i])
    if any(len(pair) != 2 for pair in parents.values()):
        raise ValueError("Cavity includes a physical boundary or nonmanifold edge")
    return local, free, rim, parents, sorted(selected)


def area_derivatives(p, polygons, free, scales):
    cols = {node: i for i, node in enumerate(free)}
    rr, cc, vv, areas = [], [], [], []
    for i, polygon in enumerate(polygons):
        xy = p[polygon]
        areas.append(area(xy))
        diff = np.roll(xy, -1, axis=0) - np.roll(xy, 1, axis=0)
        for node, (dx, dy) in zip(polygon, diff):
            if node in cols:
                j = cols[node]
                rr.extend((i, i))
                cc.extend((2*j, 2*j+1))
                vv.extend((.5 * dy * scales[j], -.5 * dx * scales[j]))
    return np.asarray(areas), csr_matrix((vv, (rr, cc)), shape=(len(polygons), 2*len(free)))


def redistribute(p, local, free, parents):
    e = np.asarray(list(parents))
    pairs = np.array(list(parents.values()))
    distances = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1)
    length = np.full(len(p), np.inf)
    for k in (0, 1):
        np.minimum.at(length, e[:, k], distances)
    scales = length[free]
    old_area = np.asarray([area(p[c]) for c in local])
    left, right = pairs.T
    base_ratio = np.maximum(old_area[left]/old_area[right], old_area[right]/old_area[left])
    # A buffer prevents moving an unsmoothed edge into the scoring window.
    buffered = np.array(BOX) + [-.00025, .00025, -.00025, .00025]
    limits = np.where(inside(p[e].mean(axis=1), buffered), 3.85, np.maximum(3.85, base_ratio))
    corners = [[c[i], c[(i+1) % len(c)], c[i-1]] for c in local for i in range(len(c))]
    current = p.copy()
    n = 2*len(free)
    track = []
    for iteration in range(35):
        a, jac = area_derivatives(current, local, free, scales)
        actual = np.maximum(a[left]/a[right], a[right]/a[left])
        score = float(np.max(actual/limits))
        track.append(score)
        if score <= 1 + 1e-9:
            break
        matrices, bounds = [], []
        for i, j in ((left, right), (right, left)):
            den = a[j]*limits
            matrices.append(diags(1/den) @ (jac[i] - diags(limits) @ jac[j]))
            bounds.append(1 - a[i]/den)
        ratio_rows = vstack(matrices).tocsr()
        a_corner, j_corner = area_derivatives(current, corners, free, scales)
        xy = current[np.asarray(corners)]
        side_product = np.linalg.norm(xy[:,1]-xy[:,0],axis=1)*np.linalg.norm(xy[:,2]-xy[:,0],axis=1)
        corner_rows = -diags(1/a_corner) @ j_corner
        corner_bound = 1 - .5*.13*side_product/a_corner
        def block(matrix, penalty):
            return hstack((matrix, csr_matrix((matrix.shape[0], n)), csr_matrix(penalty[:, None])))
        constraints = vstack((block(ratio_rows, -np.ones(ratio_rows.shape[0])),
                              block(corner_rows, np.zeros(len(corners))),
                              hstack((eye(n), -eye(n), csr_matrix((n, 1)))),
                              hstack((-eye(n), -eye(n), csr_matrix((n, 1)))))).tocsr()
        b = np.r_[*bounds, corner_bound, np.zeros(2*n)]
        result = linprog(np.r_[np.zeros(n), np.full(n, 1e-5), 1.], A_ub=constraints, b_ub=b,
                         bounds=[(-.30,.30)]*n + [(0,None)]*(n+1), method="highs")
        if not result.success:
            raise ValueError(result.message)
        step = result.x[:n].reshape(-1, 2)*scales[:, None]
        for fraction in (1., .5, .25, .125, .0625):
            trial = current.copy()
            trial[free] += fraction*step
            if min(scaled_corner(trial[c]) for c in local) < .1:
                continue
            a = np.array([area(trial[c]) for c in local])
            peak = np.max(np.maximum(a[left]/a[right], a[right]/a[left])/limits)
            if peak < score - 1e-11:
                current = trial
                break
        else:
            break
    return current, track


def build(root):
    raw = gzip.decompress((BASE/"mesh.su2.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA or ((BASE/"mesh.su2").exists() and (BASE/"mesh.su2").read_bytes() != raw):
        raise ValueError("Original mesh identity mismatch")
    p, cells, markers = read_su2(BASE/"mesh.su2")
    local, free, rim, parents, selected = select_cavity(p, cells)
    revised, history = redistribute(p, local, free, parents)
    changed = np.flatnonzero(np.any(p != revised, axis=1))
    root.mkdir(parents=True, exist_ok=False)
    sha = archive_variant(raw, root/"mesh.su2.gz", {int(i): revised[i] for i in changed})
    q, c, m = read_su2(root/"mesh.su2")
    exterior = np.ones(len(cells), dtype=bool)
    exterior[selected] = False
    exterior_nodes = np.unique(np.concatenate([cell for i, cell in enumerate(cells) if exterior[i]]))
    fixed = np.unique(np.r_[exterior_nodes, np.asarray(rim).ravel(), *[v.ravel() for v in markers.values()]])
    if not (cells == c and set(m) == set(markers) and all(np.array_equal(m[k],v) for k,v in markers.items())
            and np.array_equal(q[fixed], p[fixed]) and np.array_equal(q, revised)):
        raise ValueError("Serialized exterior or connectivity differs")
    quality = inspect_mesh(root/"mesh.su2")
    metrics = adjacent_area_ratios(q, c, BOX)
    pair = np.array(list(parents.values()))
    def ratios(points):
        a = np.array([area(points[cell]) for cell in local])
        u,v = a[pair].T
        return np.maximum(u/v, v/u)
    spill = float(np.max(ratios(q) - np.maximum(4., ratios(p))))
    ok = (quality["geometry_mesh_screen_passed"] and metrics["maximum"] <= 4 and spill <= 1e-8
          and quality["minimum_scaled_corner_jacobian"] >= .1 and quality["wall_normal_cell_height_quantiles"][-1] <= 1.05e-5)
    result = dict(original_sha256=SOURCE_SHA, mesh_sha256=sha, seed_box=CAVITY, scoring_box=BOX,
                  cavity_cells=len(selected), closed_perimeter_edges=len(rim), cavity_cell_ids=selected,
                  free_nodes=len(free), changed_node_ids=changed.tolist(), exterior_cells=int(exterior.sum()),
                  exterior_nodes=len(exterior_nodes), verified_exterior=True, identical_connectivity=True,
                  maximum_spill_above_limit=spill, maximum_normalized_ratio_iterations=history,
                  box_metrics=metrics, quality=quality, geometry_development_screen_passed=bool(ok),
                  aerodynamic_validated=False)
    (root/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k not in ("cavity_cell_ids","changed_node_ids","quality")},flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    build(parser.parse_args().root)
