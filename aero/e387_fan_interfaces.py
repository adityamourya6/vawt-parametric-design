"""Locate and classify the largest area jumps in the registered fan window."""
from collections import defaultdict
import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from aero.e387_boundary_mesh import read_su2


def window_interfaces(points, cells, box):
    xmin, xmax, ymin, ymax = box
    parents = defaultdict(list)
    for size, kind in ((3, "triangle"), (4, "quad")):
        nodes = np.asarray([cell for cell in cells if len(cell) == size], dtype=int)
        if not nodes.size:
            continue
        xy = points[nodes]
        low, high = xy.min(axis=1), xy.max(axis=1)
        overlaps = (low[:, 0] <= xmax) & (high[:, 0] >= xmin) & (low[:, 1] <= ymax) & (high[:, 1] >= ymin)
        for ids, vertices in zip(nodes[overlaps], xy[overlaps]):
            x, y = (vertices - vertices[0]).T
            area = float(abs(x @ np.roll(y, -1) - y @ np.roll(x, -1)) / 2)
            if area <= 0:
                raise ValueError("Nonpositive cell area")
            for a, b in zip(ids, np.roll(ids, -1)):
                mx, my = (points[a] + points[b]) / 2
                if xmin <= mx <= xmax and ymin <= my <= ymax:
                    parents[tuple(sorted((int(a), int(b))))].append((area, kind, ids.tolist()))
    groups = defaultdict(list)
    for edge, cells_at_edge in parents.items():
        if len(cells_at_edge) == 1:
            continue
        if len(cells_at_edge) != 2:
            raise ValueError("Nonmanifold shared edge")
        small, large = sorted(cells_at_edge)
        pair = "-".join(sorted((small[1], large[1])))
        groups[pair].append({
            "ratio": large[0] / small[0], "edge_xy": points[list(edge)].tolist(),
            "smaller": {"kind": small[1], "area": small[0], "nodes": small[2]},
            "larger": {"kind": large[1], "area": large[0], "nodes": large[2]},
        })
    return groups


def classify(points, cells, box):
    groups = window_interfaces(points, cells, box)
    return {key: {"edges": len(items), "above_four": sum(item["ratio"] > 4 for item in items),
                  "worst": max(items, key=lambda x: x["ratio"])} for key, items in sorted(groups.items())}


def audit(root):
    spec = json.loads((root / "experiment.json").read_text())
    analysis = json.loads((root / "analysis.json").read_text())
    result = {}
    for count, case in analysis["cases"].items():
        mesh = root / f"fan{count}/mesh.su2"
        archive = mesh.with_suffix(".su2.gz")
        raw = mesh.read_bytes() if mesh.exists() else gzip.decompress(archive.read_bytes())
        if hashlib.sha256(raw).hexdigest() != case["mesh_sha256"]:
            raise ValueError("Mesh identity mismatch")
        points, cells, _ = read_su2(mesh)
        groups = classify(points, cells, spec["box"])
        peak = max(v["worst"]["ratio"] for v in groups.values())
        edges = sum(v["edges"] for v in groups.values())
        if edges != case["box_metrics"]["shared_edges"] or not np.isclose(peak, case["box_metrics"]["maximum"], rtol=1e-8, atol=0):
            raise ValueError("Interface audit disagrees with registered edge count or peak")
        result[count] = {"mesh_sha256": case["mesh_sha256"], "interfaces": groups}
    (root / "interface_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    for count, case in result.items():
        print(count, [(key, v["edges"], v["above_four"], v["worst"]["ratio"], v["worst"]["larger"]["kind"])
                      for key, v in case["interfaces"].items()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    audit(parser.parse_args().root)
