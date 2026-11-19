"""Compare two linear SU2 meshes after recovering their node correspondence."""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from aero.e387_boundary_mesh import read_su2
from aero.e387_fan_gradation import BASE, protected
from aero.su2_backend import binary_hash


def oriented_cycle(nodes):
    """Ignore the starting vertex while preserving winding and edge order."""
    row = tuple(nodes)
    start = row.index(min(row))
    return row[start:] + row[:start]


def compare(reference, replay, tolerance):
    points, cells, markers = reference
    sampled, rebuilt, boundaries = replay
    distance, mapping = cKDTree(points).query(sampled)
    unique = len(np.unique(mapping))
    bijective = len(points) == len(sampled) == unique
    ref_cells = Counter(oriented_cycle(cell) for cell in cells)
    mapped_cells = Counter(oriented_cycle(mapping[cell]) for cell in rebuilt)
    boundary_counts = {}
    for name in sorted(set(markers) | set(boundaries)):
        ref = Counter(map(tuple, markers.get(name, [])))
        mapped = Counter(tuple(mapping[edge]) for edge in boundaries.get(name, []))
        boundary_counts[name] = {
            "reference_edges": sum(ref.values()), "replay_edges": sum(mapped.values()),
            "missing": (ref - mapped).total(), "extra": (mapped - ref).total(),
        }
    same_cells = ref_cells == mapped_cells
    same_boundary = markers.keys() == boundaries.keys() and all(
        item["missing"] == item["extra"] == 0 for item in boundary_counts.values()
    )
    max_distance = float(distance.max())
    return {
        "reference_nodes": len(points), "replay_nodes": len(sampled),
        "node_bijection": bijective, "renumbered_nodes": int(np.count_nonzero(mapping != np.arange(len(sampled)))),
        "mapped_points_with_coordinate_difference": int(np.count_nonzero(distance)),
        "maximum_distance_chords": max_distance, "tolerance_chords": tolerance,
        "reference_cells": len(cells), "replay_cells": len(rebuilt),
        "missing_oriented_cells": (ref_cells - mapped_cells).total(),
        "extra_oriented_cells": (mapped_cells - ref_cells).total(),
        "directed_marker_edges": boundary_counts,
        "equivalent": bijective and max_distance <= tolerance and same_cells and same_boundary,
    }


def audit(root):
    protected(root)
    replay = root / "fan7"
    ref_path, new_path = BASE / "mesh.su2", replay / "mesh.su2"
    result = compare(read_su2(ref_path), read_su2(new_path), 1e-14)
    result["original_sha256"] = binary_hash(ref_path)
    result["replay_sha256"] = binary_hash(new_path)
    result["exact_replay"] = result["original_sha256"] == result["replay_sha256"]
    result["same_specification"] = json.loads((BASE / "spec.json").read_text()) == json.loads((replay / "spec.json").read_text())
    result["same_reference_contour_file"] = binary_hash(BASE / "refined_reference.csv") == binary_hash(replay / "refined_reference.csv")
    result["registration_sha256"] = binary_hash(root / "experiment.json")
    packed = replay / "mesh.su2.gz"
    if not packed.exists():
        packed.write_bytes(gzip.compress(new_path.read_bytes(), mtime=0))
    if gzip.decompress(packed.read_bytes()) != new_path.read_bytes():
        raise ValueError("Archived control differs from the measured mesh")
    result["archive_sha256"] = binary_hash(packed)
    print(json.dumps(result, indent=2))
    (root / "control_audit.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    audit(parser.parse_args().root)
