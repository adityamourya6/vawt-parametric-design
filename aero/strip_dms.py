"""Horizontal-strip CAD adapter, strict residual roots, development-only.

Uses quarter-chord cylindrical streamtubes and dY integration. No claim of
inclined lifting-line, dynamic-stall, support or actual-CAD qualification.
"""
import numpy as np
from aero.evaluator import _geometry_check
from aero.blade_element import rotation, relative_velocity, section_load, shaft_torque
from aero.dms import solve_induction
from aero.momentum import MODEL, actuator_state
from aero.metrics import mean_performance


def strip_dms(geometry,polars_by_shape,operating,motion_sign,streamtubes=36,closure_model=MODEL,a_max=.95):
    operating.validate();_geometry_check(geometry)
    if type(motion_sign) is not int or motion_sign not in [-1,1]:raise ValueError('Explicit +/-1 motion sign required')
    if type(streamtubes) is not int or streamtubes<4:raise ValueError('At least four streamtubes required')
    missing={s['shape']['shape_id'] for s in geometry['stations']}-set(polars_by_shape)
    if missing:raise ValueError('Missing polar families for section identities')
    actuator_state(0.,closure_model)
    reference=geometry['reference_geometry'];wind=operating.wind_m_s;rho=operating.rho_kg_m3
    mu=rho*operating.kinematic_viscosity_m2_s
    omega=motion_sign*operating.tsr*wind/reference['radius_m']
    cells=[]; torque=0.;thrust=0.
    identity={'model':'horizontal_strip_dms_development_v1','closure':closure_model,
        'streamtubes':streamtubes,'a_max':a_max,'motion_sign':motion_sign,
        'area_policy':'midpoint_projected_quarter_chord_width','integration':'horizontal_dY',
        'pitching_moment_policy':'omitted_to_match_straight_development_fixture',
        'actual_design_eligible':False,'aerodynamic_validated':False}
    def failed(reason):return {**identity,'status':'incomplete','metrics':None,'cells':cells,'reason':reason}
    for si,station in enumerate(geometry['stations']):
        base=np.array(station['quarter_chord_m'],dtype=float);radius=float(np.hypot(base[0],base[2]))
        if radius<=0:raise ValueError('Positive quarter-chord strip radius required')
        origin_phase=float(np.arctan2(base[2],base[0]));polar=polars_by_shape[station['shape']['shape_id']]
        chord=station['shape']['chord_m'];dy=station['height_integration_weight_m']
        for theta in (np.arange(streamtubes)+.5)*np.pi/streamtubes:
            inlet=wind
            for side in ['upstream','downstream']:
                target=np.pi/2+(theta if side=='upstream' else -theta)
                transform=rotation(float(target-origin_phase));position=transform@base
                ec=transform@np.array(station['strip_frame']['chord']);en=transform@np.array(station['strip_frame']['normal'])
                def load(a):
                    relative=relative_velocity(position,omega,[inlet*(1-a),0,0])
                    wc=float(relative@ec);wn=float(relative@en);speed=float(np.hypot(wc,wn))
                    alpha=float(np.degrees(np.arctan2(wn,wc)));re=speed*chord/operating.kinematic_viscosity_m2_s
                    p=polar.lookup(alpha,re)
                    result=section_load(relative,ec,en,chord,rho,mu,p['cl'],p['cd'])
                    return result,alpha,re
                def loading(a):
                    return geometry['blade_count']*load(a)[0]['force_per_span_N_m'][0]/(np.pi*rho*radius*np.sin(theta)*inlet**2)
                root=solve_induction(loading,a_max=a_max,closure_model=closure_model)
                cell={'station_index':si,'shape_id':station['shape']['shape_id'],'theta_rad':float(theta),
                    'side':side,'inlet_m_s':float(inlet),**root};cells.append(cell)
                if root['status']!='converged':return failed('Induction/polar cell failed; no partial performance released')
                a=root['induction'];result,alpha,re=load(a)
                force=result['force_per_span_N_m'];q=shaft_torque(force,position)
                weight=geometry['blade_count']/(2*streamtubes)*dy
                torque+=weight*q;thrust+=weight*force[0]
                wake=inlet*actuator_state(a,closure_model)['wake_speed_ratio']
                cell.update({'alpha_deg':alpha,'reynolds':re,'disk_m_s':inlet*(1-a),
                    'wake_m_s':wake,'quarter_chord_m':position.tolist(),
                    'force_per_height_N_m':force.tolist(),'torque_per_height_N':q,'height_weight_m':dy})
                if side=='upstream' and wake<=0:return failed('Nonpositive paired wake; no clipping')
                inlet=wake
    metrics=mean_performance(torque,omega,wind,rho,reference['area_m2'],reference['radius_m'],reference['definition'])
    return {**identity,'status':'converged','metrics':metrics,'mean_thrust_N':float(thrust),'cells':cells,
        'scope':'Synthetic/diagnostic horizontal-strip calculation; supplied polar providers, no actual-design eligibility'}
