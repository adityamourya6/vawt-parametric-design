"""Independently reconstruct the original grid with VTK's Fluent reader."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkCommonCore import vtkVersion
from vtkmodules.vtkCommonDataModel import vtkCompositeDataSet
from vtkmodules.vtkIOGeometry import vtkFLUENTReader

from aero.e387_boundary_mesh import read_su2
from aero.e387_fluent_mesh import SOURCE, RECEIPT


def check_serialized(mesh, original, markers):
    """Check full-precision coordinates and the actual node pairs in the named boundary zones."""
    counts = {}
    with mesh.open(encoding="ascii") as stream:
        for line in stream:
            if line.startswith("(10 (1 "):
                points = np.array([next(stream).split() for _ in original],dtype=float)
                if not np.array_equal(points,original) or next(stream).strip()!="))":
                    raise ValueError("Serialized coordinates differ from SU2")
                counts["coordinates"] = len(points)
            for zone,label in ((4,"Airfoil"),(5,"Farfield")):
                if not line.startswith(f"(13 ({zone} "):
                    continue
                expected = {tuple(sorted(pair)) for pair in markers[label]}
                for _ in markers[label]:
                    a,b,owner,other = [int(word,16) for word in next(stream).split()]
                    if owner<=0 or other!=0:
                        raise ValueError(f"Invalid exterior face in {label}")
                    expected.remove(tuple(sorted((a-1,b-1))))
                if expected or next(stream).strip()!="))":
                    raise ValueError(f"Boundary membership differs in {label}")
                counts[label] = len(markers[label])
    if set(counts)!={"coordinates","Airfoil","Farfield"}:
        raise ValueError("Missing coordinate or boundary section")
    return counts


def verify(mesh):
    raw = gzip.decompress(SOURCE.read_bytes())
    expected_digest = json.loads(RECEIPT.read_text())["mesh_uncompressed_sha256"]
    if hashlib.sha256(raw).hexdigest()!=expected_digest:
        raise ValueError("Reference SU2 archive differs")
    with tempfile.TemporaryDirectory() as work:
        reference = Path(work)/"source.su2"
        reference.write_bytes(raw)
        original,cells,markers = read_su2(reference)
    counts = check_serialized(mesh,original,markers)
    reader = vtkFLUENTReader()
    errors = []
    reader.AddObserver("ErrorEvent", lambda *args: errors.append("reader error"))
    reader.SetFileName(str(mesh.resolve()))
    reader.Update()
    out = reader.GetOutput()
    blocks = {out.GetMetaData(i).Get(vtkCompositeDataSet.NAME()):out.GetBlock(i)
              for i in range(out.GetNumberOfBlocks())}
    names = {"fluid:fluid","interior:interior","airfoil:wall","farfield:pressure-far-field"}
    if errors or reader.GetErrorCode() or out.GetNumberOfBlocks()!=4 or set(blocks)!=names:
        raise ValueError("VTK read or zone reconstruction failed")
    grid = blocks["fluid:fluid"]
    coords = vtk_to_numpy(grid.GetPoints().GetData())
    if not np.array_equal(coords[:,:2],original.astype(coords.dtype)) or np.any(coords[:,2]):
        raise ValueError("VTK node coordinates or order differ beyond native precision")
    offsets = vtk_to_numpy(grid.GetCells().GetOffsetsArray())
    nodes = vtk_to_numpy(grid.GetCells().GetConnectivityArray())
    sizes = np.diff(offsets)
    if not np.array_equal(sizes,[len(row) for row in cells]):
        raise ValueError("VTK cell sizes or order differ from source")
    counts_by_type = {}
    min_area = np.inf
    for n in (3,4):
        recovered = nodes[offsets[:-1][sizes==n,None]+np.arange(n)]
        expected = np.array([row for row in cells if len(row)==n])
        matches = [np.all(np.roll(recovered,shift,axis=1)==expected,axis=1) for shift in range(n)]
        if not np.logical_or.reduce(matches).all():
            raise ValueError("VTK changed oriented cell connectivity")
        xy = coords[recovered,:2].astype(float)
        vectors = xy[:,1:]-xy[:,0,None]
        area = .5*np.sum(vectors[:,:-1,0]*vectors[:,1:,1]-vectors[:,:-1,1]*vectors[:,1:,0],axis=1)
        min_area = min(min_area,float(np.min(area)))
        counts_by_type[n] = len(expected)
    if min_area<=0:
        raise ValueError("An independently read cell has zero or negative area")
    return {"source_mesh_sha256":expected_digest,"fluent_mesh_sha256":hashlib.sha256(mesh.read_bytes()).hexdigest(),
            "vtk_version":vtkVersion.GetVTKVersion(),"zones":sorted(blocks),
            "oriented_triangles":counts_by_type[3],"oriented_quadrilaterals":counts_by_type[4],
            "serialized_counts":counts,"vtk_coordinate_dtype":str(coords.dtype),
            "vtk_max_abs_coordinate_error_m":float(np.max(np.abs(coords[:,:2]-original))),
            "minimum_vtk_cell_area_m2":min_area,"native_fluent_check":"pending"}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mesh",type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.mesh),indent=2))
