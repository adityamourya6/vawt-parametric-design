"""Frozen-upstream native-history audit, not an independent rotor prediction.

Tests mean-wake loading normalization and a conditional disk-velocity floor.
No change to the production/development DMS defaults is made here.
"""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from aero.match_qblade_cells import ROOT, REFERENCE
from aero.qblade_reference import read_graph, QBladePolar
from aero.momentum import actuator_state, CLASSICAL_BUHL_MODEL


def compatibility_replay(tsr=2., azimuth_cells=72):
    """Independent fixed-point roots with explicit inferred QBlade limits.

    Straight fixture only. Boundary states are labelled constrained, never
    misrepresented as residual-qualified solutions or aerodynamic validation.
    """
    if not np.isfinite(tsr) or tsr<=0:raise ValueError('Positive finite TSR required')
    if type(azimuth_cells) is not int or azimuth_cells<8 or azimuth_cells%2:
        raise ValueError('Even azimuth cell count >= 8 required')
    polar=QBladePolar(REFERENCE/'vendor_export/Polars/NACA_0021_MultiRePolar.plr')
    theta=(np.arange(azimuth_cells)+.5)*2*np.pi/azimuth_cells
    half=azimuth_cells//2; orbital=tsr*3.1
    cells=[]; wakes=[]; torques=[]
    mean_wake=None
    for j,angle in enumerate(theta):
        upstream=j<half
        if j==half:mean_wake=float(np.mean(wakes))
        inlet=3.1 if upstream else wakes[azimuth_cells-1-j]
        reference=3.1 if upstream else mean_wake
        if reference is None or reference<=0:
            return {'status':'incomplete','cp':None,'cells':cells,'reason':'Nonpositive loading reference'}
        def state(a):
            velocity=inlet*(1-a)
            if velocity<=0:velocity=.01
            al=float(np.arctan2(velocity*np.sin(angle),orbital+velocity*np.cos(angle)))
            w=float(np.hypot(velocity*np.sin(angle),orbital+velocity*np.cos(angle)))
            p=polar.lookup(float(np.degrees(al)),w*.02163/1.9964e-7)
            fx=.5*1.225*.02163*w*w*(p['cl']*np.sin(angle-al)+p['cd']*np.cos(angle-al))
            q=.5*1.225*.02163*w*w*.04830*(p['cl']*np.sin(al)-p['cd']*np.cos(al))
            return velocity,3*fx/(np.pi*1.225*.04830*reference**2)-actuator_state(float(a),CLASSICAL_BUHL_MODEL)['thrust_coefficient'],q
        grid=np.linspace(.01,.99,101); values=[state(float(a))[1] for a in grid]; roots=[]
        for k in range(1,len(grid)):
            if values[k]*values[k-1]<0:roots.append(float(brentq(lambda a:state(a)[1],grid[k-1],grid[k])))
        if len(roots)==1:a=roots[0];status='residual_root'
        elif not roots and values[0]<0:a=.01;status='constrained_lower_limit'
        elif not roots and values[-1]>0:a=.99;status='constrained_upper_limit'
        else:return {'status':'incomplete','cp':None,'cells':cells,'reason':'Unresolved root branches','roots':roots}
        velocity,residual,q=state(a)
        cells.append({'theta_deg':float(np.degrees(angle)),'side':'upstream' if upstream else 'downstream',
            'induction':a,'status':status,'residual':residual,'inlet_m_s':inlet,
            'loading_reference_m_s':reference,'disk_m_s':velocity,'torque_per_height_N':q})
        torques.append(q)
        if upstream:wakes.append(3.1*(1-2*a))
    cp=float(3*np.mean(torques)*.16258*(orbital/.04830)/(.5*1.225*3.1**3*(2*.04830*.16258)))
    error={}
    if tsr==2 and azimuth_cells==72:
        native=read_graph(ROOT/'tsr2_induction.txt')['curves'][0]
        native_disk=3.1*(1-native[:,1])
        error['max_native_disk_error_m_s']=float(max(abs(np.array([c['disk_m_s'] for c in cells])-native_disk)))
    return {'status':'completed_reference_experiment','cp':cp,'cells':cells,
        'tsr':float(tsr),'azimuth_cells':azimuth_cells,**error,
        'constrained_cells':sum(c['status']!='residual_root' for c in cells),
        'scope':'Independent straight-fixture replay with inferred limits; not residual-only solver acceptance',
        'actual_design_eligible':False,'benchmark_validation_passed':False}


def audit():
    induction=read_graph(ROOT/'tsr2_induction.txt')['curves'][0]
    ac=read_graph(ROOT/'tsr2_alpha_cl.txt')['curves'][0]
    wc=read_graph(ROOT/'tsr2_speed_cd.txt')['curves'][0]
    theta=np.radians(induction[:,0]); a_global=induction[:,1]
    disk=3.1*(1-a_global); alpha=np.radians(ac[:,0]); speed=wc[:,0]
    fx=.5*1.225*.02163*speed**2*(ac[:,1]*np.sin(theta-alpha)+wc[:,1]*np.cos(theta-alpha))
    q=.5*1.225*.02163*speed**2*.04830*(ac[:,1]*np.sin(alpha)-wc[:,1]*np.cos(alpha))
    paired=3.1*(1-2*a_global[:36])
    mean_wake=float(np.mean(paired))
    polar=QBladePolar(REFERENCE/'vendor_export/Polars/NACA_0021_MultiRePolar.plr')
    rows=[]
    for i,inlet in enumerate(paired):
        j=71-i; angle=theta[j]
        local=1-disk[j]/inlet if inlet>0 else None
        ct=float(3*fx[j]/(np.pi*1.225*.04830*mean_wake**2))
        interior=bool(local is not None and .011<local<.989)
        row={'upstream_theta_deg':float(induction[i,0]),'downstream_theta_deg':float(induction[j,0]),
            'paired_inlet_m_s':float(inlet),'native_disk_m_s':float(disk[j]),
            'native_local_induction_if_positive_inlet':None if local is None else float(local),
            'interior_positive_inlet':interior,
            'mean_wake_loading_residual':None if not interior else ct-actuator_state(float(local),CLASSICAL_BUHL_MODEL)['thrust_coefficient']}
        def state(a):
            # Observed floor is conditional on nonpositive velocity, not max(V,.01).
            velocity=float(inlet*(1-a))
            if velocity<=0:velocity=.01
            chord=6.2+velocity*np.cos(angle); normal=velocity*np.sin(angle)
            w=float(np.hypot(chord,normal)); al=float(np.arctan2(normal,chord))
            p=polar.lookup(float(np.degrees(al)),w*.02163/1.9964e-7)
            force=.5*1.225*.02163*w*w*(p['cl']*np.sin(angle-al)+p['cd']*np.cos(angle-al))
            loading=3*force/(np.pi*1.225*.04830*mean_wake**2)
            return velocity,loading-actuator_state(float(a),CLASSICAL_BUHL_MODEL)['thrust_coefficient']
        # Diagnostic bounded roots; endpoints expose an inferred iteration limit.
        grid=np.linspace(.01,.99,101); roots=[]
        values=[state(float(a))[1] for a in grid]
        for k in range(1,len(grid)):
            if values[k]*values[k-1]<0:
                roots.append(float(brentq(lambda a:state(a)[1],grid[k-1],grid[k])))
        if len(roots)==1:
            selected=roots[0]; status='residual_root'
        elif not roots and values[0]<0:
            selected=.01; status='lower_limit_hypothesis'
        elif not roots and values[-1]>0:
            selected=.99; status='upper_limit_hypothesis'
        else:selected=None;status='unresolved_roots'
        row.update({'replay_status':status,'roots':roots,'replay_induction':selected,
            'replay_disk_m_s':None if selected is None else state(selected)[0],
            'replay_residual':None if selected is None else state(selected)[1]})
        rows.append(row)
    errors=[abs(r['replay_disk_m_s']-r['native_disk_m_s']) for r in rows if r['replay_disk_m_s'] is not None]
    residuals=[abs(r['mean_wake_loading_residual']) for r in rows if r['interior_positive_inlet']]
    cp=float(3*np.mean(q)*.16258*(6.2/.04830)/(.5*1.225*3.1**3*(2*.04830*.16258)))
    native_cp=float(read_graph(REFERENCE/'cp_curve.txt')['curves'][0][0,1])
    return {'scope':'Frozen native upstream and native force-history audit; not independent full rotor validation',
        'mean_upstream_equilibrium_m_s':mean_wake,'interior_downstream_samples':len(residuals),
        'max_interior_loading_residual':max(residuals),'max_replayed_downstream_disk_error_m_s':max(errors),
        'native_history_integrated_cp':cp,'native_reported_cp':native_cp,'cp_difference':cp-native_cp,
        'conditional_nonpositive_velocity_floor_m_s':.01,'induction_limits_hypothesis':[.01,.99],
        'benchmark_validation_passed':False,'actual_design_eligible':False,'cells':rows}


if __name__=='__main__':
    result=audit()
    (ROOT/'downstream_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cells'},indent=2))
    replay=compatibility_replay()
    (ROOT/'compatibility_replay.json').write_text(json.dumps(replay,indent=2)+'\n')
    print(json.dumps({k:v for k,v in replay.items() if k!='cells'},indent=2))
