"""Find whether a cut along existing shared mesh edges can isolate the fan window."""
import argparse
import hashlib
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from aero.e387_boundary_mesh import read_su2


def edge_table(cells):
    """Store each directed cell incidence with its parent cell ID."""
    blocks, owners = [], []
    sizes = np.fromiter(map(len, cells), dtype=int)
    for k in np.unique(sizes):
        parent = np.flatnonzero(sizes == k)
        ids = np.asarray([cells[i] for i in parent])
        edges = np.stack((ids, np.roll(ids, -1, axis=1)), axis=-1).reshape(-1, 2)
        blocks.append(np.sort(edges, axis=1))
        owners.append(np.repeat(parent, k))
    return np.vstack(blocks), np.concatenate(owners)


def partition(old_points, old_cells, points, cells, box, peak_node):
    distance, mapping = cKDTree(old_points).query(points)
    matched = distance <= 1e-12
    if len(np.unique(mapping[matched])) != int(matched.sum()):
        raise ValueError("Ambiguous common point mapping")
    old_edges, _ = edge_table(old_cells)
    old_keys = np.unique(old_edges[:, 0] * len(old_points) + old_edges[:, 1])
    incidences, parents = edge_table(cells)
    keys = incidences[:, 0] * len(points) + incidences[:, 1]
    order = np.argsort(keys)
    ids, start, count = np.unique(keys[order], return_index=True, return_counts=True)
    if count.max() > 2:
        raise ValueError("Nonmanifold input")
    ends = np.column_stack(divmod(ids, len(points)))
    mapped_ends = np.sort(mapping[ends], axis=1)
    common = matched[ends].all(axis=1) & np.isin(mapped_ends[:, 0] * len(old_points) + mapped_ends[:, 1], old_keys)
    # Crossing a non-common internal edge is mandatory when growing a donor
    # region whose seam may contain only existing edges of both meshes.
    joined = (count == 2) & ~common
    a = parents[order[start[joined]]]
    b = parents[order[start[joined] + 1]]
    graph = coo_matrix((np.ones(len(a), dtype=np.int8), (a, b)), shape=(len(cells), len(cells)))
    ncomponents, labels = connected_components(graph, directed=False)
    x, y = points[ends].mean(axis=1).T
    x0, x1, y0, y1 = box
    target = (count == 2) & (x0 <= x) & (x <= x1) & (y0 <= y) & (y <= y1)
    seed = np.unique(np.r_[parents[order[start[target]]], parents[order[start[target]+1]]])
    chosen = np.unique(labels[seed])
    forced = np.isin(labels, chosen)
    used = np.unique(incidences[forced[parents]])
    peak_ring = [i for i, cell in enumerate(cells) if peak_node in cell]
    return {
        "matched_nodes": int(matched.sum()), "total_candidate_nodes": len(points),
        "shared_edges": int(common.sum()), "components_after_cutting_all_shared_edges": int(ncomponents),
        "seed_window_edges": int(target.sum()), "seed_cells": len(seed), "required_donor_cells": int(forced.sum()),
        "required_xy_min": points[used].min(axis=0).tolist(), "required_xy_max": points[used].max(axis=0).tolist(),
        "peak_node": int(peak_node), "peak_ring_cells": len(peak_ring),
        "peak_ring_cells_forced_into_donor_region": int(forced[peak_ring].sum()),
        "can_preserve_entire_peak_ring_with_existing_edge_cut": not bool(forced[peak_ring].any()),
        "scope": "Shared-edge seams on the existing two meshes, keeping every parent of a registered-window shared edge. A disjoint peak ring is necessary, not sufficient to certify a stitched mesh.",
    }


def audit(patch):
    folder = patch / "paired_maps302"
    maps = json.loads((folder / "maps.json").read_text())
    src = Path(json.loads((patch / "continuous_protocol.json").read_text())["control"])
    old, new = src / "run/mesh.su2", patch / "mesh.su2"
    for path, label in ((old, "original"), (new, "revised")):
        raw = path.read_bytes() if path.exists() else gzip.decompress(path.with_suffix(".su2.gz").read_bytes())
        if hashlib.sha256(raw).hexdigest() != maps[label]["mesh_sha256"]:
            raise ValueError("Mesh identity differs from the residual map")
    op, oc, _ = read_su2(old)
    p, c, _ = read_su2(new)
    box = json.loads((patch.parent / "experiment.json").read_text())["box"]
    peak = maps["revised"]["fields"]["rms[Rho]"]["peak_mesh_node"]
    result = partition(op, oc, p, c, box, peak)
    result["mesh_hashes"] = {key: value["mesh_sha256"] for key, value in maps.items()}
    (folder / "interface_feasibility.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    audit(parser.parse_args().root)
