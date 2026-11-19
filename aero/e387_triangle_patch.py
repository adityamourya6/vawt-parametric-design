"""Run the registered fixed-quad triangle relocation feasibility experiment."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from aero.e387_boundary_mesh import inspect_mesh, read_su2
from aero.e387_fan_gradation import adjacent_area_ratios
from aero.e387_fan_interfaces import window_interfaces
from aero.e387_vertex_feasibility import area, displace, neighborhood


def score(points, cells, box):
    groups = window_interfaces(points, cells, box)
    items = [item for group in groups.values() for item in group]
    worst = max(items, key=lambda item: item["ratio"])
    return worst, sum(max(0., item["ratio"] - 4) for item in items)


def scaled_corner(vertices):
    forward = np.roll(vertices, -1, axis=0) - vertices
    back = np.roll(vertices, 1, axis=0) - vertices
    sine = (forward[:, 0]*back[:, 1] - forward[:, 1]*back[:, 0])
    return float(min(sine / (np.linalg.norm(forward, axis=1) * np.linalg.norm(back, axis=1))))


def ratios_at_affected_edges(points, cells, parents):
    areas = {i: area(points[cells[i]]) for pair in parents.values() for i in pair}
    return {edge: max(areas[i], areas[j]) / min(areas[i], areas[j]) for edge, (i, j) in parents.items()}


def patch(points, cells, markers, box):
    fixed = {v for cell in cells if len(cell) == 4 for v in cell}
    fixed.update(v for name in markers for edge in markers[name] for v in edge)
    current = points.copy()
    moves, affected = [], {}
    for _ in range(30):
        worst, excess = score(current, cells, box)
        if worst["ratio"] <= 4:
            break
        vertices = set(worst["smaller"]["nodes"] + worst["larger"]["nodes"]) - fixed
        best = None
        for node in sorted(vertices):
            proposed, attempt = displace(current, cells, node, 3.95)
            incident, parents = neighborhood(cells, node)
            if min(scaled_corner(proposed[cells[i]]) for i in incident) < .1:
                continue
            peak, new_excess = score(proposed, cells, box)
            if new_excess >= excess - 1e-9 or peak["ratio"] > worst["ratio"] + 1e-10:
                continue
            # Compare every affected edge to the original fan28, including
            # adjacent edges outside the registered scoring window.
            original = ratios_at_affected_edges(points, cells, parents)
            revised = ratios_at_affected_edges(proposed, cells, parents)
            if any(revised[e] > max(4., original[e]) + 1e-8 for e in parents):
                continue
            if best is None or new_excess < best[0]:
                best = new_excess, proposed, parents, dict(attempt, window_peak=peak["ratio"], excess=new_excess)
        if best is None:
            break
        _, current, parents, move = best
        affected.update(parents)
        moves.append(move)
    return current, moves, affected, fixed


def archive_variant(source, destination, updated):
    lines = source.splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.startswith(b"NPOIN")) + 1
    count = int(lines[start-1].split(b"=")[1])
    seen = set()
    for i in range(start, start + count):
        node = int(lines[i].split()[2])
        if node in updated:
            x, y = updated[node]
            lines[i] = f"{x:.17g} {y:.17g} {node}\n".encode()
            seen.add(node)
    if seen != updated.keys():
        raise ValueError("Missing coordinates in serialization")
    raw = b"".join(lines)
    destination.write_bytes(gzip.compress(raw, mtime=0))
    return hashlib.sha256(raw).hexdigest()


def run(root):
    folder = root / "triangle_patch"
    folder.mkdir(exist_ok=False)
    path = root / "fan28/mesh.su2"
    source = gzip.decompress(path.with_suffix(".su2.gz").read_bytes())
    identity = hashlib.sha256(source).hexdigest()
    spec = json.loads((root / "experiment.json").read_text())
    if identity != json.loads((root / "analysis.json").read_text())["cases"]["28"]["mesh_sha256"]:
        raise ValueError("Source archive changed")
    if path.exists() and path.read_bytes() != source:
        raise ValueError("Raw mesh differs from the archive")
    points, cells, markers = read_su2(path)
    revised, moves, affected, fixed = patch(points, cells, markers, spec["box"])
    changed = np.flatnonzero(np.any(points != revised, axis=1))
    packed = folder / "mesh.su2.gz"
    variant_sha = archive_variant(source, packed, {int(i): revised[i] for i in changed})
    mesh_path = packed.with_suffix("")
    p, c, m = read_su2(mesh_path)
    exact = (np.array_equal(p, revised) and c == cells and m.keys() == markers.keys()
             and all(np.array_equal(m[k], v) for k, v in markers.items()) and not fixed.intersection(changed))
    if not exact:
        raise ValueError("Coordinate, connectivity or fixed-vertex round trip failed")
    old = ratios_at_affected_edges(points, cells, affected)
    new = ratios_at_affected_edges(p, c, affected)
    outside_limits = sum(new[e] > max(4., old[e]) + 1e-8 for e in affected)
    metrics = adjacent_area_ratios(p, c, spec["box"])
    quality = inspect_mesh(mesh_path)
    passed = (metrics["maximum"] <= min(4., .5 * spec["baseline_box_metrics"]["maximum"])
              and not outside_limits and quality["geometry_mesh_screen_passed"]
              and quality["minimum_scaled_corner_jacobian"] >= .1
              and quality["wall_normal_cell_height_quantiles"][-1] <= 1.05e-5 and len(p) <= 400000)
    result = dict(original_sha256=identity, mesh_sha256=variant_sha, moves=moves,
                  changed_nodes=changed.tolist(), affected_edges=len(affected),
                  affected_edges_exceeding_safeguard=outside_limits, fixed_geometry_and_topology=exact,
                  box_metrics=metrics, quality=quality, geometry_development_screen_passed=bool(passed),
                  aerodynamic_validated=False)
    (folder / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("quality", "moves")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    run(parser.parse_args().root)
