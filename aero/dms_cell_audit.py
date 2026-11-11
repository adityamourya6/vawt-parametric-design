"""Independent scalar replay of frozen failed DMS cells; no performance repair.

python -m aero.dms_cell_audit NEW_OUTPUT_DIRECTORY
"""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from aero.benchmark_polars import NACA0021Fixture
from aero.blade_element import relative_velocity, section_load
from aero.momentum import actuator_state
from aero.polars import PolarUnavailable


def scalar_loading(inputs, cell, induction, polar, loading_factor, theta=None,
                   zero_drag=False):
    """Independent velocity-triangle/force projection, per unit blade height."""
    g = inputs['rotor']; theta = cell['theta_rad'] if theta is None else theta
    signed_theta = theta if cell['side']=='upstream' else -theta
    velocity = cell['inlet_m_s']*(1.-induction)
    orbital = inputs['tsr']*inputs['wind_m_s']
    wc = orbital+velocity*np.cos(signed_theta)
    wn = velocity*np.sin(signed_theta)
    speed = np.hypot(wc,wn); alpha = np.degrees(np.arctan2(wn,wc))
    re = inputs['rho_kg_m3']*speed*g['chord_m']/inputs['mu_Pa_s']
    coefficients = polar.lookup(float(alpha),float(re))
    cd = 0. if zero_drag else coefficients['cd']
    force = .5*inputs['rho_kg_m3']*g['chord_m']*speed**2*(
        cd*np.cos(signed_theta-np.radians(alpha))+
        coefficients['cl']*np.sin(signed_theta-np.radians(alpha)))
    ct = loading_factor*g['blade_count']*force/(
        np.pi*inputs['rho_kg_m3']*g['radius_m']*np.sin(theta)*cell['inlet_m_s']**2)
    return {'ct':float(ct), 'force_per_height_N_m':float(force),
        'alpha_deg':float(alpha), 'reynolds':float(re)}


def vector_loading(inputs, cell, induction, polar, loading_factor):
    g=inputs['rotor']; theta=cell['theta_rad']; xs=-1 if cell['side']=='upstream' else 1
    r=g['radius_m']*np.array([xs*np.sin(theta),0.,np.cos(theta)])
    ec=np.array([np.cos(theta),0.,-xs*np.sin(theta)]); en=-r/g['radius_m']
    omega=inputs['tsr']*inputs['wind_m_s']/g['radius_m']
    w=relative_velocity(r,omega,[cell['inlet_m_s']*(1.-induction),0.,0.])
    alpha=float(np.degrees(np.arctan2(w@en,w@ec)))
    re=float(inputs['rho_kg_m3']*np.linalg.norm(w)*g['chord_m']/inputs['mu_Pa_s'])
    po=polar.lookup(alpha,re)
    load=section_load(w,ec,en,g['chord_m'],inputs['rho_kg_m3'],inputs['mu_Pa_s'],po['cl'],po['cd'])
    return float(loading_factor*g['blade_count']*load['force_per_span_N_m'][0]/(
        np.pi*inputs['rho_kg_m3']*g['radius_m']*np.sin(theta)*cell['inlet_m_s']**2))


def finite_cell_loading(inputs,cell,induction,polar,loading_factor,count,order=8):
    """Frozen inlet/induction, Gauss force integral and exact projected width.

    This changes cell quadrature only, not the upstream solution. It is a
    local causal control, not a full finite-cell DMS rotor calculation.
    """
    nodes,weights=np.polynomial.legendre.leggauss(order)
    half=np.pi/(2*count); theta=cell['theta_rad']
    forces=[scalar_loading(inputs,cell,induction,polar,loading_factor,
        theta=float(theta+half*x))['force_per_height_N_m'] for x in nodes]
    integral=half*float(weights@forces)
    width=inputs['rotor']['radius_m']*(np.cos(theta-half)-np.cos(theta+half))
    return loading_factor*inputs['rotor']['blade_count']*integral/(
        np.pi*inputs['rho_kg_m3']*width*cell['inlet_m_s']**2)


def audit(destination, source='output/aero_dms_development/20261110/checked'):
    out=Path(destination); out.mkdir(parents=True,exist_ok=False)
    polar=NACA0021Fixture(); summaries=[]
    for path in sorted(Path(source).glob('*.json')):
        data=json.loads(path.read_text())
        if not isinstance(data,dict) or data.get('status')!='incomplete': continue
        inputs=data['inputs']; cell=data['cells'][-1]
        # The v1 incomplete return omitted controls. Resolve only known frozen
        # campaign names; new solver failures now carry them explicitly.
        if path.stem=='source_geometry_paper_kappa': factor=4.; count=30
        elif path.stem=='source_geometry_low_tsr': factor=1.; count=30
        elif path.stem.startswith('development_refine_'):
            factor=1.; count=int(path.stem.rsplit('_',1)[1])
        else: raise ValueError('Unknown historical case; numerical controls must be explicit')
        grid=np.unique(np.r_[np.linspace(0.,.7,501),np.nextafter(.7,1.),np.linspace(.700001,.95,501)])
        rows=[]
        for a in grid:
            scalar=scalar_loading(inputs,cell,float(a),polar,factor)
            vector=vector_loading(inputs,cell,float(a),polar,factor)
            closure=actuator_state(float(a))['thrust_coefficient']
            rows.append({'induction':float(a), 'blade_ct':scalar['ct'], 'closure_ct':closure,
                'residual':scalar['ct']-closure, 'scalar_vector_error':abs(scalar['ct']-vector)})
        left=scalar_loading(inputs,cell,.7,polar,factor)['ct']-actuator_state(.7)['thrust_coefficient']
        right=scalar_loading(inputs,cell,float(np.nextafter(.7,1.)),polar,factor)['ct']-actuator_state(float(np.nextafter(.7,1.)))['thrust_coefficient']
        controls=[]
        for a in [0.,.4,.7,float(np.nextafter(.7,1.)),.95,.995]:
            closure=actuator_state(a)['thrust_coefficient']
            control={'induction':a}
            functions={'midpoint':lambda:scalar_loading(inputs,cell,a,polar,factor)['ct'],
                'finite_cell_order8':lambda:finite_cell_loading(inputs,cell,a,polar,factor,count),
                'zero_drag':lambda:scalar_loading(inputs,cell,a,polar,factor,zero_drag=True)['ct']}
            for name,function in functions.items():
                try: control[name]={'status':'computed','residual':function()-closure}
                except PolarUnavailable as error:
                    control[name]={'status':'polar_unavailable','residual':None,'reason':str(error)}
            controls.append(control)
        category='closure_branch_gap' if left>0 and right<0 else 'positive_residual_through_sampled_domain' if min(r['residual'] for r in rows)>0 else 'other_unresolved'
        result={'case':path.stem,'category':category,'source':path.as_posix(),
            'source_sha256_lf':hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
            'historical_control_resolution':'Explicit named cases from frozen run_dms_development campaign, commit dc76436',
            'inputs':inputs,'failed_cell':cell,'loading_factor':factor,'streamtubes':count,
            'residual_at_branch_left':left,'residual_at_branch_right':right,
            'max_scalar_vector_ct_error':max(r['scalar_vector_error'] for r in rows),
            'dense_scan':rows,'local_controls':controls,'metrics':None,'aerodynamic_validated':False,
            'scope':'Failed-cell diagnosis only. Finite scan is not proof of global root absence. Gauss8 uses frozen inlet and induction; zero drag changes physics; extension to .995 changes search domain. None is an accepted repair.'}
        (out/(path.stem+'.json')).write_text(json.dumps(result,indent=2,allow_nan=False))
        summaries.append({k:result[k] for k in ['case','category','residual_at_branch_left','residual_at_branch_right','max_scalar_vector_ct_error']})
    (out/'summary.json').write_text(json.dumps(summaries,indent=2))
    print(json.dumps(summaries,indent=2))
    return summaries


if __name__=='__main__': audit(sys.argv[1])
