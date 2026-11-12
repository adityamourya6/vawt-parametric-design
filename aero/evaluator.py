"""Versioned development evaluator boundary; no actual-CAD force release yet."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import numpy as np
from aero.coverage import operating_coverage
from aero.blade_element import rotation
from aero.polars import PolarFamily, PolarUnavailable
from aero.qblade_downstream_audit import compatibility_replay
from aero.match_qblade_cells import REFERENCE

VERSION='dms_evaluator_interface_v1'
FIXTURE={'kind':'qblade_straight_fixture_v1','radius_m':.0483,'height_m':.16258,
    'chord_m':.02163,'blade_count':3}


@dataclass(frozen=True)
class OperatingPoint:
    wind_m_s:float
    tsr:float
    rho_kg_m3:float=1.225
    kinematic_viscosity_m2_s:float=1.9964e-7

    def validate(self):
        values=[self.wind_m_s,self.tsr,self.rho_kg_m3,self.kinematic_viscosity_m2_s]
        if any(isinstance(x,bool) for x in values) or not np.all(np.isfinite(values)) or min(values)<=0:
            raise ValueError('Positive finite operating values required')


def _hash(path):return hashlib.sha256(Path(path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()


def _geometry_check(geometry):
    if geometry.get('units')!='SI' or geometry.get('model')!='horizontal_strip_geometry_v1':
        raise ValueError('Expected SI horizontal-strip geometry v1')
    if not np.allclose(geometry['rotation_axis'],[0,-1,0],atol=1e-12):
        raise ValueError('Unsupported geometry rotation axis')
    if type(geometry['blade_count']) is not int or geometry['blade_count']<1:raise ValueError('Invalid blade count')
    stations=geometry['stations']
    if len(stations)<2:raise ValueError('At least two stations required')
    heights=[s['height_m'] for s in stations]
    if not np.all(np.isfinite(heights)) or np.any(np.diff(heights)<=0):raise ValueError('Invalid station order')
    height=geometry['active_blade_height_m']
    weights=[s['height_integration_weight_m'] for s in stations]
    if not np.isfinite(height) or height<=0 or not np.all(np.isfinite(weights)) or min(weights)<=0 or not np.isclose(sum(weights),height):
        raise ValueError('Invalid height integration weights')
    for station in stations:
        shape=station['shape']; frame=station['strip_frame']
        basis=np.column_stack([frame[k] for k in ['chord','normal','span']])
        if basis.shape!=(3,3) or not np.all(np.isfinite(basis)) or not np.allclose(basis.T@basis,np.eye(3),atol=1e-9) or np.linalg.det(basis)<.999999:
            raise ValueError('Invalid section frame')
        if not np.allclose(frame['span'],[0,1,0],atol=1e-9):raise ValueError('Unsupported strip span')
        if not np.isfinite(shape['chord_m']) or shape['chord_m']<=0 or not shape.get('shape_id'):
            raise ValueError('Missing section shape identity/chord')
        if not np.all(np.isfinite(station['quarter_chord_m'])):raise ValueError('Invalid station position')
    reference=geometry['reference_geometry']
    if not np.all(np.isfinite([reference['radius_m'],reference['area_m2']])) or min(reference['radius_m'],reference['area_m2'])<=0:
        raise ValueError('Invalid reference geometry')


def preflight(geometry,operating,polar_documents=None,motion_sign=None):
    """Audit actual-section identities and sampled uninduced lookup coverage.

    A passed sampled lookup is not coverage of all induced solver queries.
    Invalid schemas raise ValueError; missing applicability inputs are blockers.
    """
    operating.validate();_geometry_check(geometry)
    if motion_sign is not None and (type(motion_sign) is not int or motion_sign not in [-1,1]):
        raise ValueError('Motion sign must be -1, +1 or unspecified')
    blockers=[]; shapes=sorted({s['shape']['shape_id'] for s in geometry['stations']})
    if motion_sign is None:blockers.append('rotation_convention_unconfirmed')
    families={}; missing=[]; rejected={}
    for shape in shapes:
        documents=(polar_documents or {}).get(shape,[])
        if not documents:missing.append(shape);continue
        if any(d['request']['shape_id']!=shape for d in documents):raise ValueError('Polar shape identity mismatch')
        try:families[shape]=PolarFamily(documents)
        except PolarUnavailable as error:rejected[shape]=str(error)
    if missing:blockers.append('missing_section_polars')
    if rejected:blockers.append('unqualified_section_polars')
    coverage=None
    if motion_sign is not None:
        coverage=operating_coverage(geometry,winds=(operating.wind_m_s,),tsrs=(operating.tsr,),
            rho=operating.rho_kg_m3,mu=operating.rho_kg_m3*operating.kinematic_viscosity_m2_s,
            motion_sign=motion_sign,azimuth_count=72)
    queries=0; failures=0
    if motion_sign is not None:
        omega=motion_sign*operating.tsr*operating.wind_m_s/geometry['reference_geometry']['radius_m']
        for station in geometry['stations']:
            family=families.get(station['shape']['shape_id'])
            if family is None:continue
            for phase in np.arange(72)*2*np.pi/72:
                transform=rotation(phase);position=transform@np.array(station['quarter_chord_m'])
                velocity=np.array([operating.wind_m_s,0,0])-np.cross([0,-omega,0],position)
                chord=transform@np.array(station['strip_frame']['chord']);normal=transform@np.array(station['strip_frame']['normal'])
                wc=float(velocity@chord);wn=float(velocity@normal);speed=float(np.hypot(wc,wn))
                queries+=1
                try:family.lookup(float(np.degrees(np.arctan2(wn,wc))),speed*station['shape']['chord_m']/operating.kinematic_viscosity_m2_s)
                except PolarUnavailable:failures+=1
    if failures:blockers.append('sampled_uninduced_polar_coverage_gap')
    # The straight reference solver must never substitute a mean rotor for CAD.
    blockers.append('actual_geometry_dms_adapter_not_qualified')
    return {'interface':VERSION,'status':'blocked','blockers':blockers,'metrics':None,
        'shape_count':len(shapes),'missing_shape_ids':missing,'rejected_shapes':rejected,
        'qualified_polar_family_count':len(families),'sampled_uninduced_coverage':coverage,
        'sampled_polar_queries':queries,'failed_sampled_polar_queries':failures,
        'coverage_scope':'Sampled uninduced ranges only; induced-flow coverage not established',
        'actual_design_eligible':False,'aerodynamic_validated':False}


def evaluate_fixture(geometry,operating,polar_path,motion_sign,azimuth_cells=288):
    """Supported reference route only: reject inputs the fixed solver cannot honor."""
    operating.validate()
    if geometry!=FIXTURE:raise ValueError('Compatibility backend supports only the frozen straight fixture')
    if type(motion_sign) is not int or motion_sign!=1:raise ValueError('Fixture requires positive CAD phase / angular axis -Y')
    expected=[3.1,1.225,1.9964e-7]
    if [operating.wind_m_s,operating.rho_kg_m3,operating.kinematic_viscosity_m2_s]!=expected:
        raise ValueError('Compatibility backend cannot honor changed fluid/wind inputs')
    if not 2<=operating.tsr<=3:raise ValueError('TSR outside reference campaign domain [2,3]')
    manifest=json.loads((REFERENCE/'manifest.json').read_text())
    expected_hash=manifest['export_text_sha256_lf']['vendor_export/Polars/NACA_0021_MultiRePolar.plr']
    canonical=REFERENCE/'vendor_export/Polars/NACA_0021_MultiRePolar.plr'
    if _hash(polar_path)!=expected_hash or _hash(canonical)!=expected_hash:
        raise ValueError('Polar content differs from qualified reference input')
    run=compatibility_replay(operating.tsr,azimuth_cells)
    metrics=None
    if run['cp'] is not None:
        omega=operating.tsr*operating.wind_m_s/geometry['radius_m']
        power=run['cp']*.5*operating.rho_kg_m3*operating.wind_m_s**3*(2*geometry['radius_m']*geometry['height_m'])
        metrics={'cp':run['cp'],'cq':run['cp']/operating.tsr,'power_W':power,
            'torque_Nm':power/omega,'omega_rad_s':omega}
    return {'interface':VERSION,'status':run['status'],'metrics':metrics,
        'input_identity':{'geometry':geometry,'operating':vars(operating),'motion_sign':motion_sign,
            'polar_sha256_lf':expected_hash,'azimuth_cells':azimuth_cells},
        'numerical_completion':run['status']=='completed_reference_experiment',
        'constrained_cells':run.get('constrained_cells'),'cells':run['cells'],
        'qualification_scope':'Straight reference compatibility; inferred limits; neither physical nor actual-CAD validation',
        'actual_design_eligible':False,'aerodynamic_validated':False}
