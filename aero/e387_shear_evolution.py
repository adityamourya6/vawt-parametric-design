"""Locate the original E387 skin-friction drift and check first-layer velocities."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from aero.e387_boundary_mesh import boundary_loop, read_su2
from aero.e387_nearwall_audit import boundary_geometry, first_layer_neighbors
from aero.e387_slow_drag import CONTROL
from aero.e387_state_evolution import load_state
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options
from aero.su2_wall_probe import read_surface

PREVIOUS = Path("output/e387_fan_gradation/20261120/slow_drag_accounting/analysis.json")
STATIONS = (.1, .25, .5, .75, .9)


def matching_indices(query, points, tolerance):
    distance, index = cKDTree(points).query(query)
    if distance.max() > tolerance or len(np.unique(index)) != len(query):
        raise ValueError("Coordinate correspondence failed")
    return index


def audit(dest):
    previous = json.loads(PREVIOUS.read_text())["original"]
    source = CONTROL / "run"
    receipt = json.loads((CONTROL / "analysis.json").read_text())
    states = {s["local_inner_iter"]: s for s in receipt["snapshots"]}
    cfg = options(source / "case.cfg")
    with gzip.open(source / "mesh.su2.gz", "rb") as archive:
        mesh_hash = hashlib.file_digest(archive,"sha256").hexdigest()
    raw_mesh = source / "mesh.su2"
    if mesh_hash != previous["mesh_sha256"] or (raw_mesh.exists() and binary_hash(raw_mesh) != mesh_hash):
        raise ValueError("Original mesh identity changed")
    mesh, cells, markers = read_su2(source / "mesh.su2")
    edges = markers["Airfoil"]
    wall = boundary_loop(mesh, edges)
    wall_ids = matching_indices(wall, mesh, 1e-12)
    normal, length, tangent = boundary_geometry(wall)
    unit_normal = normal / length[:, None]
    adjacent = first_layer_neighbors(cells, edges)
    angle = np.deg2rad(float(cfg["AOA"]))
    wind = np.array([np.cos(angle), np.sin(angle)])
    tangent[tangent @ wind < 0] *= -1
    x = (wall[:, 0] - wall[:, 0].min()) / np.ptp(wall[:, 0])
    stations = []
    for fraction in STATIONS:
        near = np.flatnonzero(np.abs(x-fraction) < .01)
        for side, sign in (("upper", 1), ("lower", -1)):
            side_nodes = near[unit_normal[near, 1]*sign > 0]
            i = int(side_nodes[np.argmin(np.abs(x[side_nodes]-fraction))])
            outward = [j for j in adjacent[wall_ids[i]] if (mesh[j]-wall[i]) @ unit_normal[i] > 0]
            j = min(outward, key=lambda node: np.linalg.norm(mesh[node]-wall[i]))
            stations.append({"side":side,"target":fraction,"x":float(x[i]),"index":i,"off_wall":int(j)})

    cd, samples, hashes = {}, {}, {}
    for index in (200, 250, 300):
        state = states[index]
        native = source / f"restart_flow_{index:06d}.dat"
        surface = source / f"surface_flow_{index:06d}.vtk"
        coords, fields, meta = load_state(native, len(mesh))
        wall_hash = binary_hash(surface)
        if meta["sha256"] != state["restart"]["sha256"] or wall_hash != state["wall_sha256"]:
            raise ValueError("Snapshot differs from solver receipt")
        hashes[str(index+1)] = [meta["sha256"],wall_hash]
        velocity = fields["Velocity"][matching_indices(mesh, coords, 1e-10)]
        xy, data = read_surface(surface)
        order = matching_indices(wall, xy[:, :2], 1e-6)
        if len(order) != len(xy) or np.linalg.norm(velocity[wall_ids], axis=1).max() > 1e-10:
            raise ValueError("Wall coverage or no-slip check failed")
        cf = data["Skin_Friction_Coefficient"][order, :2]
        cd[index] = (cf @ wind)*length/float(cfg["REF_AREA"])
        samples[index] = []
        for station in stations:
            i, j = station["index"], station["off_wall"]
            speed = (velocity[j]-velocity[wall_ids[i]]) @ tangent[i]
            samples[index].append({"velocity_over_freestream":float(speed/float(cfg["MACH_NUMBER"])),
                                   "tangential_cf":float(cf[i] @ tangent[i]),
                                   "wall_viscosity":float(data["Laminar_Viscosity"][order[i]])})

    bands = np.digitize(x, [.1,.7,.95])
    intervals = {}
    for a,b in [(200,250),(250,300),(200,300)]:
        change = cd[b]-cd[a]
        key = f"{a+1}-{b+1}"
        ref = previous["intervals"][key]["tangential_delta_cd"]
        if abs(change.sum()-ref) > 1e-12:
            raise ValueError("Regional shear does not close to previous integrated drag budget")
        intervals[key] = {"signed_by_chord":np.bincount(bands,weights=change,minlength=4).tolist(),
                          "absolute_by_chord":np.bincount(bands,weights=abs(change),minlength=4).tolist()}
    lines = ["# E387 wall shear and adjacent flow", "",
             "Original mesh, solver updates 201 to 301. Each station uses the same wall node and first fluid neighbor at every update.",
             "", "| Surface | x/c | First-cell tangential speed / freestream, 201 to 301 | Tangential skin friction, 201 to 301 | Wall viscosity change |",
             "|---|---:|---:|---:|---:|"]
    for station, old, new in zip(stations,samples[200],samples[300]):
        u, cf, mu = "velocity_over_freestream", "tangential_cf", "wall_viscosity"
        lines.append(f"| {station['side']} | {station['x']:.3f} | {old[u]:.5f} to {new[u]:.5f} | "
                     f"{old[cf]:.5f} to {new[cf]:.5f} | {100*(new[mu]/old[mu]-1):+.3f}% |")
    lines += ["", "| Chord interval | Signed shear drag change | Fraction of absolute nodal change |","|---|---:|---:|"]
    interval = intervals["201-301"]
    for region, signed, magnitude in zip(["<0.1","0.1 to <0.7","0.7 to <0.95",">=0.95"],
                                          interval["signed_by_chord"],interval["absolute_by_chord"]):
        lines.append(f"| {region} | {signed:.8f} | {100*magnitude/sum(interval['absolute_by_chord']):.2f}% |")
    lines += ["","The speed is sampled at one adjoining fluid node per station. It measures local velocity evolution; "
              "a full boundary-layer thickness and the separate effects of transport and turbulence closure require other evidence."]
    result = {"snapshots_sha256":hashes, "stations":stations, "samples_by_completed_update":{i+1:v for i,v in samples.items()},
              "intervals":intervals, "qualified_coefficients":None}
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    (dest/"REPORT.md").write_text("\n".join(lines)+"\n")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    audit(parser.parse_args().destination)
