"""Generate a section mesh using an externally installed, pinned Gmsh API."""
import json
from pathlib import Path
import sys
import numpy as np
from aero.evaluator import _hash


def mesh(root,package_directory):
    root=Path(root)
    if (root/'mesh_report.json').exists() or (root/'section.msh').exists():raise ValueError('Refusing to overwrite meshing evidence')
    sys.path.insert(0,str(Path(package_directory).resolve()))
    import gmsh
    gmsh.initialize(['section_mesh','-nopopup'])
    gmsh.logger.start()
    report={'gmsh_version':gmsh.__version__,'source_geometry_sha256_lf':_hash(root/'section.geo'),
        'aerodynamic_validated':False,'cfd_mesh_accepted':False}
    try:
        if gmsh.__version__!='4.15.2':raise ValueError('Gmsh 4.15.2 required')
        gmsh.open(str((root/'section.geo').resolve()))
        gmsh.model.mesh.generate(2)
        types,tags,_=gmsh.model.mesh.getElements(2)
        ids=np.concatenate(tags)
        quality=gmsh.model.mesh.getElementQualities(ids,'minSJ')
        if not len(ids) or not np.all(np.isfinite(quality)) or min(quality)<=0:raise ValueError('Empty mesh or nonpositive sampled scaled Jacobian')
        groups={gmsh.model.getPhysicalName(dim,tag):len(gmsh.model.getEntitiesForPhysicalGroup(dim,tag)) for dim,tag in gmsh.model.getPhysicalGroups()}
        if set(groups)!={'airfoil','farfield','fluid'}:raise ValueError('Missing physical boundary labels')
        gmsh.write(str((root/'section.msh').resolve()))
        report.update({'status':'mesh_generated_geometry_screen_passed','surface_elements':len(ids),
            'nodes':len(gmsh.model.mesh.getNodes()[0]),'minimum_scaled_jacobian':float(min(quality)),
            'physical_groups':groups,'element_types':list(map(int,types)),
            'mesh_sha256_lf':_hash(root/'section.msh')})
    except Exception as error:
        report.update({'status':'failed','reason':str(error)})
    finally:
        (root/'mesher.log').write_text('\n'.join(gmsh.logger.get())+'\n')
        gmsh.logger.stop();gmsh.finalize()
    report['scope']='Geometry/element orientation screen only; no solved y+, mesh independence, solver import or force convergence'
    (root/'mesh_report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    return report


if __name__=='__main__':mesh(sys.argv[1],sys.argv[2])
