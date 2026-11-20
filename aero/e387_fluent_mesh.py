"""Export the pinned two-dimensional E387 grid as a face-based Fluent ASCII mesh."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import tempfile

import numpy as np

from aero.e387_boundary_mesh import read_su2

SOURCE = Path("output/e387_fresh_convergence/20261118/continuous301/run/mesh.su2.gz")
RECEIPT = Path("output/e387_fan_gradation/20261120/fluent_readiness/readiness.json")
ZONES = ((3, 2, "interior", "interior"), (4, 3, "wall", "airfoil"),
         (5, 9, "pressure-far-field", "farfield"))


def face_zones(points, cells, markers):
    """c0 lies left of the directed edge; its outward normal points to c1."""
    if set(markers) != {"Airfoil", "Farfield"}:
        raise ValueError("Unexpected SU2 boundary names")
    boundary = {}
    for label, segments in markers.items():
        for a, b in segments:
            key = tuple(sorted((a,b)))
            if key in boundary:
                raise ValueError("Duplicate marked boundary edge")
            boundary[key] = label.lower()
    for count in (3,4):
        selected = [c for c in cells if len(c)==count]
        if selected:
            offsets = points[np.asarray(selected)[:,1:]] - points[np.asarray(selected)[:,0],None]
            twice_area = np.sum(offsets[:,:-1,0]*offsets[:,1:,1] - offsets[:,:-1,1]*offsets[:,1:,0],axis=1)
            if np.any(twice_area<=0):
                raise ValueError("Input must have positive counterclockwise cell areas")
    edges = {}
    for cell_id, nodes in enumerate(cells,1):
        for a,b in zip(nodes,nodes[1:]+nodes[:1]):
            key = (min(a,b),max(a,b))
            if key in edges:
                x,y,c0,c1 = edges[key]
                if c1 or (x,y)!=(b,a):
                    raise ValueError("Nonmanifold or inconsistently oriented face")
                edges[key] = (x,y,c0,cell_id)
            else:
                edges[key] = (a,b,cell_id,0)
    zones = {name:[] for _,_,_,name in ZONES}
    for key,(a,b,c0,c1) in edges.items():
        label = boundary.pop(key,"interior")
        if (label=="interior") != bool(c1):
            raise ValueError("SU2 marker and cell adjacency disagree")
        zones[label].append((a+1,b+1,c0,c1))
    if boundary:
        raise ValueError("Orphaned boundary segments")
    return zones


def _write_mesh(destination):
    receipt = json.loads(RECEIPT.read_text())
    raw = gzip.decompress(SOURCE.read_bytes())
    if hashlib.sha256(raw).hexdigest()!=receipt["mesh_uncompressed_sha256"]:
        raise ValueError("Archived mesh differs from verified reference")
    with tempfile.TemporaryDirectory() as work:
        mesh = Path(work)/"mesh.su2"
        mesh.write_bytes(raw)
        points,cells,markers = read_su2(mesh)
    zones = face_zones(points,cells,markers)
    nfaces = sum(map(len,zones.values()))
    if len(points)-nfaces+len(cells)!=0 or sum(map(len,cells))!=nfaces+len(zones["interior"]):
        raise ValueError("Annulus topology or cell-face incidence check failed")
    with destination.open("x",encoding="ascii",newline="\n") as output:
        output.write('(0 "E387 original pilot16 mesh in metres")\n(2 2)\n')
        output.write(f"(10 (0 1 {len(points):x} 0 2))\n(12 (0 1 {len(cells):x} 0))\n(13 (0 1 {nfaces:x} 0))\n")
        output.write(f"(10 (1 1 {len(points):x} 1 2)(\n")
        for x,y in points:
            output.write(f"{x:.17g} {y:.17g}\n")
        output.write(f"))\n(12 (2 1 {len(cells):x} 1 0)(\n")
        for row in cells:
            output.write({3:"1\n",4:"3\n"}[len(row)])
        output.write("))\n")
        start = 1
        for zone,bc,_,name in ZONES:
            faces = zones[name]
            end = start+len(faces)-1
            output.write(f"(13 ({zone:x} {start:x} {end:x} {bc:x} 2)(\n")
            for a,b,c0,c1 in faces:
                output.write(f"{a:x} {b:x} {c0:x} {c1:x}\n")
            output.write("))\n")
            start = end+1
        output.write("(45 (2 fluid fluid 1)())\n")
        for zone,_,kind,name in ZONES:
            output.write(f"(45 ({zone} {kind} {name} 1)())\n")
    return {"nodes":len(points),"cells":len(cells),"faces":{k:len(v) for k,v in zones.items()}}


def export(destination):
    with tempfile.TemporaryDirectory(dir=destination.parent) as work:
        staged = Path(work)/"e387.msh"
        counts = _write_mesh(staged)
        os.link(staged,destination)
    print(json.dumps(counts))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    export(parser.parse_args().destination)
