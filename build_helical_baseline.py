"""Stage 1: recover a baseline surface from section samples, not saved poles.

This is a high-dimensional baseline reconstruction, not yet a low-dimensional
optimisation generator or a reimplementation of the SOLIDWORKS loft algorithm.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import BSpline
from reproduce_blade import Blade, mesh_checks, write_mesh, write_iges, preview

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'reports/helical_baseline'
DEFAULT_INPUT=ROOT/'designs/helical_blade_baseline.json'
DEFAULT_OUTPUT=ROOT/'output/section_reconstruction_baseline'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def greville(knots,degree):
    knots=np.asarray(knots,dtype=float)
    count=len(knots)-degree-1
    return np.clip(np.array([np.mean(knots[i+1:i+degree+1]) for i in range(count)]),knots[degree],knots[-degree-1])


def extract(path):
    source=SOURCE/'blade_nurbs_baseline.json'
    reference=Blade(source)
    # Original CAD has three input sketches; these 13 sections capture the
    # already-constructed CAD interpolation, and are not new native sketches.
    record={'schema_version':1,'mode':'verified_baseline_reconstruction',
            'units':'mm','axis':'Y','design_id':'section_reconstruction_baseline',
            'source_equations_sha256':sha(source),
            'validation_reference':'reports/helical_baseline/source_sketches/rotor_recheck.igs',
            'validation_reference_sha256':sha(SOURCE/'source_sketches/rotor_recheck.igs'),
            'construction_helix':deepcopy(reference.data['construction_helix']),
            'blade_span_y_mm':[0,410],
            'native_loft_profiles':['Sketch4','Sketch7','Sketch9'],
            'section_origin':'Samples of the verified finished CAD surface, not raw native sketch exports.',
            'patches':{}}
    for sid in [101,63]:
        s=reference.data['surfaces'][str(sid)]
        if not np.all(np.asarray(s['weights'])==1):
            raise ValueError('Stage 1 supports this baseline with unit weights only')
        u=greville(s['knots_u'],s['degree_u']);v=greville(s['knots_v'],s['degree_v'])
        record['patches'][str(sid)]={
            'degree_u':s['degree_u'],'degree_v':s['degree_v'],
            'knots_u':s['knots_u'],'knots_v':s['knots_v'],
            'parameter_bounds':s['parameter_bounds'],
            'sample_parameters_u':u.tolist(),'sample_parameters_v':v.tolist(),
            'points_mm':reference.grid(sid,u,v).tolist()}
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(record,indent=2))
    print(f'Extracted section inputs (no surface control points): {path}')


def validate_patch(p):
    for axis in ['u','v']:
        degree=p['degree_'+axis]
        if type(degree) is not int or degree!=3:
            raise ValueError('Baseline patches must remain cubic')
        k=np.asarray(p['knots_'+axis],dtype=float)
        t=np.asarray(p['sample_parameters_'+axis],dtype=float)
        count=len(k)-degree-1
        if count<degree+1 or len(t)!=count or not np.all(np.isfinite(k)) or not np.all(np.isfinite(t)):
            raise ValueError('Invalid basis dimensions or non-finite parameters')
        if np.any(np.diff(k)<0) or np.any(np.diff(t)<=0):
            raise ValueError('Knots must be nondecreasing; samples strictly increasing')
        if t[0]<k[degree] or t[-1]>k[-degree-1]:
            raise ValueError('Samples outside B-spline domain')
    xyz=np.asarray(p['points_mm'],dtype=float)
    if xyz.shape!=(len(p['sample_parameters_u']),len(p['sample_parameters_v']),3) or not np.all(np.isfinite(xyz)):
        raise ValueError('Invalid section sample dimensions or coordinates')


def reconstruct(record):
    if record['schema_version']!=1 or record['mode']!='verified_baseline_reconstruction' or record['units']!='mm':
        raise ValueError('Unsupported input schema, mode or units')
    if set(record['patches'])!={'63','101'}:
        raise ValueError('Expected exactly the two original side patches')
    output={'units':'mm','axis':'Y','blade_span_y_mm':record['blade_span_y_mm'],
            'construction_helix':record['construction_helix'],'blade_surface_pairs':[[63,101]],'surfaces':{}}
    diagnostics={}
    for sid,p in record['patches'].items():
        validate_patch(p)
        u=np.array(p['sample_parameters_u']);v=np.array(p['sample_parameters_v'])
        bu=BSpline(p['knots_u'],np.eye(len(u)),p['degree_u'])(u)
        bv=BSpline(p['knots_v'],np.eye(len(v)),p['degree_v'])(v)
        if max(np.linalg.cond(bu),np.linalg.cond(bv))>1e8:
            raise ValueError('Ill-conditioned reconstruction basis')
        samples=np.array(p['points_mm'])
        cp=np.empty_like(samples)
        for coordinate in range(3):
            # Q = Bu P Bv^T. Two linear solves; no approximation or smoothing.
            left=np.linalg.solve(bu,samples[:,:,coordinate])
            cp[:,:,coordinate]=np.linalg.solve(bv,left.T).T
        output['surfaces'][sid]={key:deepcopy(p[key]) for key in ['degree_u','degree_v','knots_u','knots_v','parameter_bounds']}
        output['surfaces'][sid].update(weights=np.ones(cp.shape[:2]).tolist(),
                                       control_points_mm=cp.tolist(),source_transform_id=0)
        diagnostics[sid]={'section_count':len(v),'samples_per_section':len(u),
                           'u_basis_condition_number':float(np.linalg.cond(bu)),
                           'v_basis_condition_number':float(np.linalg.cond(bv)),
                           'input_sample_residual_mm':float(max(np.linalg.norm(np.stack([bu@cp[:,:,i]@bv.T for i in range(3)],axis=-1)-samples,axis=-1).ravel()))}
    return output,diagnostics


def build(path,destination):
    record=json.loads(path.read_text())
    source_equations=SOURCE/'blade_nurbs_baseline.json'
    if sha(source_equations)!=record['source_equations_sha256']:
        raise ValueError('Source equations changed; review provenance first')
    source_metadata=json.loads(source_equations.read_text())
    if record['construction_helix']!=source_metadata['construction_helix'] or record['blade_span_y_mm']!=source_metadata['blade_span_y_mm']:
        raise ValueError('Height/helix variations are not implemented in the baseline reconstruction stage')
    reference_path=ROOT/record['validation_reference']
    if sha(reference_path)!=record['validation_reference_sha256']:
        raise ValueError('Validation reference changed; review provenance first')
    equations,diagnostics=reconstruct(record)
    # Holdout checks use an independently parsed fresh CAD export, not input samples.
    sys.path.insert(0,str(ROOT/'tools'))
    from analyze_iges_baseline import IGES
    oracle=IGES(reference_path)
    candidate=Blade.__new__(Blade);candidate.data=equations
    errors=[];patch_results={}
    for sid in [101,63]:
        bounds=equations['surfaces'][str(sid)]['parameter_bounds']
        u=np.linspace(*bounds[:2],47);v=np.linspace(*bounds[2:],41)
        a=candidate.grid(sid,u,v);b=oracle.nurbs_surface(sid,u=u,vv=v)[0]
        e=np.linalg.norm(a-b,axis=-1);errors.extend(e.ravel())
        patch_results[str(sid)]={'holdout_grid_points':e.size,'max_error_mm':float(e.max()),'rms_error_mm':float(np.sqrt(np.mean(e*e)))}
    maximum=float(max(errors))
    # This stage cannot publish modified geometry with inherited native cap trims.
    if maximum>1e-7:
        raise ValueError(f'Baseline surface error {maximum:g} mm exceeds 1e-7 mm; no CAD files exported')
    destination.mkdir(parents=True,exist_ok=True)
    (destination/'blade_equations.json').write_text(json.dumps(equations,indent=2))
    reread=write_iges(candidate,destination)
    iges_error=0.
    for sid in [101,63]:
        d=equations['surfaces'][str(sid)]['parameter_bounds']
        u=np.linspace(*d[:2],19);v=np.linspace(0,1,17)
        iges_error=max(iges_error,float(np.linalg.norm(candidate.grid(sid,u,v)-reread.nurbs_surface(sid,u=u,vv=v)[0],axis=-1).max()))
    vertices,faces=candidate.mesh(201,201);mesh=mesh_checks(vertices,faces)
    valid=mesh['all_edges_have_two_faces'] and mesh['consistent_edge_orientation'] and mesh['euler_characteristic']==2 and mesh['minimum_triangle_area_mm2']>0 and iges_error<1e-8
    if not valid:raise RuntimeError('Reconstructed export failed topology/numeric checks')
    write_mesh(vertices,faces,destination);preview(candidate,destination)
    original=json.loads((ROOT/'output/mathematical_blade/validation.json').read_text())['fine_mesh']
    result={'stage':'Section-based baseline reconstruction','checks_pass':True,
            'input_path':str(path.relative_to(ROOT)),'input_sha256':sha(path),
            'reference_sha256':sha(reference_path),'reconstruction':diagnostics,
            'holdout_surface_checks':patch_results,'max_surface_error_mm':maximum,
            'maximum_allowed_baseline_error_mm':1e-7,
            'regenerated_iges_max_sample_error_mm':iges_error,'mesh':mesh,
            'relative_mesh_volume_difference_from_baseline':abs(mesh['volume_mm3']-original['volume_mm3'])/original['volume_mm3'],
            'limitations':['Uses 13 derived sections and the original spline basis to preserve native interpolation; does not recreate the native three-sketch loft algorithm.',
                           'Helix settings describe source construction; changing those metadata fields does not regenerate geometry in this stage.',
                           'Native CAD solid import/sewing, native volume comparison and rigorous global surface-deviation checks remain unperformed.',
                           'Not yet an optimiser-ready low-dimensional generator.']}
    (destination/'validation.json').write_text(json.dumps(result,indent=2))
    (destination/'input.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(result,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['extract','build'])
    parser.add_argument('input',nargs='?',type=Path,default=DEFAULT_INPUT)
    parser.add_argument('--output',type=Path,default=DEFAULT_OUTPUT)
    args=parser.parse_args()
    path=args.input.resolve();destination=args.output.resolve()
    if not path.is_relative_to(ROOT) or not destination.is_relative_to(ROOT):
        raise ValueError('Keep reconstruction inputs and outputs inside the project')
    if args.command=='extract':extract(path)
    else:build(path,destination)


if __name__=='__main__':main()
