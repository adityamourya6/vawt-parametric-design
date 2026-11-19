"""Bound the best adjacent area ratio attainable by moving one triangle apex."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from aero.e387_boundary_mesh import read_su2
from aero.e387_fan_interfaces import classify


def area(vertices):
    x, y = (vertices - vertices[0]).T
    return float((x @ np.roll(y, -1) - y @ np.roll(x, -1)) / 2)


def edges(cell):
    return [tuple(sorted((a, b))) for a, b in zip(cell, cell[1:] + cell[:1])]


def neighborhood(cells, node):
    incident = [i for i, cell in enumerate(cells) if node in cell]
    if not incident or any(len(cells[i]) != 3 for i in incident):
        raise ValueError("Expected an interior triangle-only vertex")
    star_edges = {edge for i in incident for edge in edges(cells[i])}
    nodes = {v for e in star_edges for v in e}
    parents = defaultdict(list)
    for i, cell in enumerate(cells):
        if nodes.isdisjoint(cell):
            continue
        for edge in edges(cell):
            if edge in star_edges:
                parents[edge].append(i)
    if any(len(pair) != 2 for pair in parents.values()):
        raise ValueError("Expected two parents at every affected edge")
    return incident, parents


def displace(points, cells, node, target):
    incident, parents = neighborhood(cells, node)
    neighbors = sorted({v for i in incident for v in cells[i]} - {node})
    scale = np.linalg.norm(points[neighbors] - points[node], axis=1).min()
    active = sorted({i for pair in parents.values() for i in pair})
    start, gradients = {}, {}
    for i in active:
        cell = cells[i]
        xy = points[cell]
        start[i] = area(xy)
        if start[i] <= 0:
            raise ValueError("Expected counterclockwise input")
        grad = np.zeros(2)
        if i in incident:
            for axis in (0, 1):
                trial = xy.copy()
                trial[cell.index(node), axis] += scale
                grad[axis] = area(trial) - start[i]
        gradients[i] = grad

    def solve(ratio):
        # Counterclockwise areas are affine in a single moving vertex.
        # Positive areas and both orderings A <= ratio*B are linear inequalities.
        rows, rhs = [], []
        for i in incident:
            rows.append(-gradients[i] / start[i])
            rhs.append(1 - 1e-10)
        for a, b in parents.values():
            for i, j in ((a, b), (b, a)):
                rows.append((gradients[i] - ratio * gradients[j]) / start[j])
                rhs.append(ratio - start[i] / start[j])
        matrix = np.column_stack([rows, np.zeros(len(rows))]).tolist()
        matrix.extend([[1, 0, -1], [-1, 0, -1], [0, 1, -1], [0, -1, -1]])
        result = linprog([0, 0, 1], A_ub=matrix, b_ub=rhs + [0] * 4,
                         bounds=[(None, None), (None, None), (0, None)], method="highs")
        if result.status not in (0, 2):
            raise ValueError(result.message)
        return result

    def peak(areas):
        return max(max(areas[i], areas[j]) / min(areas[i], areas[j]) for i, j in parents.values())

    low, high = 1., peak(start)
    for _ in range(26):
        mid = (low + high) / 2
        if solve(mid).success:
            high = mid
        else:
            low = mid
    strict = solve(target)
    # Use the target witness when feasible, otherwise verify the minimax estimate.
    solution = strict if strict.success else solve(high + 1e-6)
    if not solution.success:
        raise ValueError("Could not recover a local witness")
    delta = scale * solution.x[:2]
    moved = points.copy()
    moved[node] += delta
    measured = {i: area(moved[cells[i]]) for i in active}
    actual = peak(measured)
    if min(measured.values()) <= 0 or actual > (target if strict.success else high) + 1e-5:
        raise ValueError("Independent polygon check failed")
    return moved, {"node": int(node), "incident_triangles": len(incident), "affected_edges": len(parents),
                   "original_local_peak": peak(start), "target": target, "target_feasible_to_solver_tolerance": bool(strict.success),
                   "estimated_minimum_local_peak": high, "delta_xy_chords": delta.tolist(),
                   "verified_local_peak": actual, "minimum_positive_area": min(measured.values())}


def audit(root):
    from hashlib import sha256
    import gzip
    evidence = json.loads((root / "interface_audit.json").read_text())["28"]
    path = root / "fan28/mesh.su2"
    raw = path.read_bytes() if path.exists() else gzip.decompress(path.with_suffix(".su2.gz").read_bytes())
    if sha256(raw).hexdigest() != evidence["mesh_sha256"]:
        raise ValueError("Input mesh differs from the audited candidate")
    points, cells, markers = read_su2(path)
    worst = evidence["interfaces"]["quad-triangle"]["worst"]
    (node,) = set(worst["smaller"]["nodes"]) - set(worst["larger"]["nodes"])
    if any(node in edge for marker in markers.values() for edge in marker):
        raise ValueError("Apex lies on a physical boundary")
    moved, result = displace(points, cells, node, 4.)
    box = json.loads((root / "experiment.json").read_text())["box"]
    groups = classify(moved, cells, box)
    result.update(mesh_sha256=evidence["mesh_sha256"], window_max_after_trial=max(v["worst"]["ratio"] for v in groups.values()),
                  window_edges_above_four_after_trial=sum(v["above_four"] for v in groups.values()),
                  scope="In-memory single-apex area feasibility. No production mesh or CFD result.")
    print(json.dumps(result, indent=2))
    (root / "single_apex_feasibility.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    audit(parser.parse_args().root)
