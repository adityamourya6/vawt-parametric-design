"""Reconcile paired E387 residual maps after one isolated endpoint update."""
import argparse
import gzip
import json
from pathlib import Path
import tempfile

import numpy as np
from scipy.spatial import cKDTree

from aero.e387_boundary_mesh import read_su2
from aero.e387_cfl200_residuals import configuration
from aero.e387_hybrid_residuals import RESIDUALS, residual_summary
from aero.e387_patch_continuous import inputs
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE
from aero.su2_wall_probe import read_surface


def spatial_masks(xy, box):
    x, y = xy.T
    a, b, c, d = box
    fan = (a <= x) & (x <= b) & (c <= y) & (y <= d)
    te = (x > .95) & (x < 1.05) & (np.abs(y) < .05)
    wake = x > 1.2
    return {"upper_fan_box": fan, "rest_of_trailing_edge_box": te & ~fan,
            "downstream_x_gt_1p2": wake, "remaining_domain": ~(te | wake | fan)}


def case(root, label, source, archive, expected_state, box):
    dest = root / label
    source_hash = binary_hash(source / "restart_flow.dat")
    if source_hash != expected_state:
        raise ValueError("Source endpoint disagrees with verified snapshot")
    mesh_hash = json.loads((source / "run.json").read_text())["input_sha256"]["mesh.su2"]
    with tempfile.TemporaryDirectory() as temp:
        mesh = Path(temp) / "mesh.su2"
        mesh.write_bytes(gzip.decompress(archive.read_bytes()))
        if binary_hash(mesh) != mesh_hash:
            raise ValueError("Archived mesh differs from source run")
        cfg = Path(temp) / "input.cfg"
        cfg.write_text(configuration((source / "case.cfg").read_text()))
        batch = run(EXECUTABLE, cfg, mesh, dest, iterations=1, timeout_s=300, threads=1,
                    restart_source=source / "restart_flow.dat", iteration_offset=301,
                    history_fields=HISTORY, stop_condition=history_guard)
        points, _, _ = read_su2(mesh)
    if batch["status"] != "batch_completed" or batch["history_rows"] != 1:
        raise ValueError(f"{label} diagnostic update failed")
    before, after = options(source / "case.cfg"), options(dest / "case.cfg")
    delta = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
    if delta != {"ITER", "OUTPUT_FILES", "RESTART_SOL"} or after["RESTART_SOL"] != "YES":
        raise ValueError("Unexpected diagnostic option changes")
    row = read_history(dest / "history.csv")[0]
    if any(row[k] > -6 for k in ("LinSolRes", "LinSolResTurb", "LinSolResTrans")):
        raise ValueError("Inner solve missed its target")
    if any(binary_hash(p) != source_hash for p in [source / "restart_flow.dat", dest / "restart_input.dat"]):
        raise ValueError("Restart provenance failed")
    volume = dest / "flow.vtk"
    packed = dest / "flow.vtk.gz"
    packed.write_bytes(gzip.compress(volume.read_bytes(), mtime=0))
    xyz, data = read_surface(volume)
    if not np.all(np.isfinite(xyz)) or np.any(xyz[:, 2] != 0) or len(xyz) != len(points):
        raise ValueError("Invalid volume coordinates")
    d, ids = cKDTree(points).query(xyz[:, :2])
    if len(np.unique(ids)) != len(points) or d.max() > 1e-5:
        raise ValueError("Volume coordinates do not map uniquely to the mesh")
    masks = spatial_masks(points[ids], box)
    if not np.all(np.sum(list(masks.values()), axis=0) == 1):
        raise ValueError("Spatial regions are not a partition")
    fields = {}
    for var, history in RESIDUALS:
        values = data[var]
        stats = residual_summary(values, row[history], masks)
        peak = int(ids[np.argmax(abs(values))])
        stats.update(peak_mesh_node=peak, peak_xy=points[peak].tolist())
        fields[history] = stats
    return {"mesh_sha256": mesh_hash, "source_restart_sha256": source_hash,
            "volume_sha256": binary_hash(volume), "compressed_sha256": binary_hash(packed),
            "maximum_node_mapping_distance_chords": float(d.max()), "fields": fields}


def study(patch):
    _, control = inputs(patch)
    comparison = json.loads((patch / "continuous301/comparison.json").read_text())
    original = json.loads((control / "analysis.json").read_text())
    if not all(comparison["checks"].values()) or not original["limited_numerical_checks_passed"]:
        raise ValueError("Both 301-update endpoints must pass integrity checks")
    folder = patch / "paired_maps302"
    folder.mkdir(exist_ok=False)
    (folder / ".gitignore").write_text("mesh.su2\nflow*.vtk\nrestart_input.dat\n")
    box = json.loads((patch.parent / "experiment.json").read_text())["box"]
    result = {}
    for label, source, archive, endpoint in [
        ("original", control / "run", control / "run/mesh.su2.gz", original["snapshots"][-1]["restart"]["sha256"]),
        ("revised", patch / "continuous301", patch / "mesh.su2.gz", comparison["states"]["300"]["restart"]["sha256"]),
    ]:
        result[label] = case(folder, label, source, archive, endpoint, box)
    (folder / "maps.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: {v: {"peak_xy": a["peak_xy"], "raw_log_rms": a["export_log10_rms"],
                              "fractions": {n: d["squared_residual_share"] for n, d in a["regions"].items()}}
                          for v, a in s["fields"].items()} for k, s in result.items()}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    study(parser.parse_args().root)
