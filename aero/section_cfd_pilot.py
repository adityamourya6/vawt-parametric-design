"""Prepare baseline signed coverage and solver-neutral 2D section pilot inputs."""
import json
from pathlib import Path
import sys
import numpy as np
from aero.coverage import operating_coverage
from aero.evaluator import _hash
from aero.section_qualification import SOURCE
from aero.xfoil import coordinate_text

POLICY=Path('aero/operating_policy.json')


def load_motion_policy():
    policy=json.loads(POLICY.read_text())
    if policy['motion_sign_relative_to_positive_CAD_phase']!=-1 or policy['angular_axis']!=[0,1,0]:
        raise ValueError('Unexpected approved motion policy')
    return policy


def mesh_geometry(shape):
    """Polygonal geometry seed; wall-layer suitability must be checked after meshing."""
    xy=np.array(shape['coordinates'])[:-1];count=len(xy)
    lines=['// Normalized chord = 1. Geometry seed, not CFD-qualified mesh.',
        'Mesh.Algorithm = 6;','Mesh.MshFileVersion = 2.2;']
    for i,(x,y) in enumerate(xy,1):lines.append(f'Point({i}) = {{{x:.12g}, {y:.12g}, 0, 0.005}};')
    for i in range(1,count+1):lines.append(f'Line({i}) = {{{i}, {i+1 if i<count else 1}}};')
    lines.append('Curve Loop(1) = {'+','.join(map(str,range(1,count+1)))+'};')
    # Large circular far field; refinement/domain independence still required.
    k=count+1
    for j,(x,y) in enumerate([(.5,0),(20.5,0),(.5,20),(-19.5,0),(.5,-20)]):
        lines.append(f'Point({k+j}) = {{{x}, {y}, 0, 1.0}};')
    for j in range(4):lines.append(f'Circle({k+j}) = {{{k+1+j}, {k}, {k+1+(j+1)%4}}};')
    lines += ['Curve Loop(2) = {'+','.join(str(k+j) for j in range(4))+'};',
        'Plane Surface(1) = {2,1};',
        'Physical Curve("airfoil", 1) = {'+','.join(map(str,range(1,count+1)))+'};',
        'Physical Curve("farfield", 2) = {'+','.join(str(k+j) for j in range(4))+'};',
        'Physical Surface("fluid", 3) = {1};',
        'Field[1] = BoundaryLayer;',
        'Field[1].CurvesList = {'+','.join(map(str,range(1,count+1)))+'};',
        'Field[1].Size = 0.00005;','Field[1].Ratio = 1.15;',
        'Field[1].Thickness = 0.02;','Field[1].Quads = 1;',
        'BoundaryLayer Field = 1;']
    return '\n'.join(lines)+'\n'


def prepare(destination):
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    geometry=json.loads(SOURCE.read_text());policy=load_motion_policy()
    coverage=operating_coverage(geometry,motion_sign=policy['motion_sign_relative_to_positive_CAD_phase'])
    coverage['motion_policy_id']=policy['policy_id'];coverage['operating_conditions_status']='Provisional winds/TSRs; rotation direction approved separately'
    (out/'baseline_coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
    station=geometry['stations'][8];shape=station['shape']
    (out/'section.dat').write_text(coordinate_text(shape['shape_id'],shape['coordinates']))
    (out/'section.geo').write_text(mesh_geometry(shape))
    cases=[]
    for angle in [-20.,0.,10.,20.,30.,40.,50.]:
        a=np.radians(angle)
        cases.append({'angle_deg':angle,'reynolds':100000.,'chord':1.,'density':1.,
            'velocity':[float(np.cos(a)),float(np.sin(a)),0.],
            'dynamic_viscosity':1e-5,'reference_area_per_unit_span':1.,
            'force_projection':{'drag':[float(np.cos(a)),float(np.sin(a)),0.],
                'lift':[float(-np.sin(a)),float(np.cos(a)),0.]},
            'status':'prepared_not_run','cl':None,'cd':None,'cm':None})
    spec={'schema_version':1,'kind':'solver_neutral_2D_static_section_pilot',
        'motion_policy':policy,'source_geometry':str(SOURCE),'source_geometry_sha256_lf':_hash(SOURCE),
        'station_index':8,'shape_id':shape['shape_id'],'actual_chord_m':shape['chord_m'],
        'units':'Nondimensional section similarity: c=1, U=1, rho=1, mu=1/Re; not prescribed physical air properties',
        'angle_convention':'Positive alpha: relative velocity has positive exported normal component; matches blade_element atan2',
        'cases':cases,'initial_model_candidates':['laminar unsteady sensitivity','transition-capable URANS after backend/version verification'],
        'model_scope':'Model candidates are unapproved assumptions; fully turbulent SST alone does not establish low-Re transition accuracy',
        'verification_plan':{'mesh_sizes_relative':[1.,.70710678,.5],
            'time_steps_convective':[.01,.005,.0025],
            'farfield_radius_chords':[20.,30.],
            'required_checks':['valid boundary labels and positive Jacobians','geometry tessellation sensitivity','wall resolution from solved y+; initial target <=1',
                'mass imbalance','iterative residuals plus force-history convergence','statistical averaging for shedding; no steady convergence assumed',
                'mesh/time/domain sensitivity of mean Cl,Cd,Cm','transition/turbulence assumption sensitivity','independent known-airfoil backend benchmark before custom-polar release']},
        'mesh_status':'Geometry seed only; no mesh or wall-resolution acceptance implied',
        'solver_status':'not_run_no_qualified_backend','aerodynamic_validated':False,'actual_design_eligible':False,
        'source_sha256_lf':{str(p):_hash(p) for p in [POLICY,Path('aero/section_cfd_pilot.py')]}}
    (out/'pilot.json').write_text(json.dumps(spec,indent=2)+'\n')
    return spec


if __name__=='__main__':prepare(sys.argv[1])
