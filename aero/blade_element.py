"""Common signs and sectional loads; no induction model or performance claims."""
import numpy as np

def rotation(phase_rad):
    c,s=np.cos(phase_rad),np.sin(phase_rad)
    return np.array([[c,0.,-s],[0.,1.,0.],[s,0.,c]])

def relative_velocity(position_m,omega_rad_s,wind_m_s,induced_m_s=None):
    r=np.asarray(position_m,dtype=float);wind=np.asarray(wind_m_s,dtype=float)
    induced=np.zeros(3) if induced_m_s is None else np.asarray(induced_m_s,dtype=float)
    if r.shape!=(3,) or wind.shape!=(3,) or induced.shape!=(3,) or not np.all(np.isfinite(np.r_[r,wind,induced,omega_rad_s])):raise ValueError('Finite 3D positions and velocities required')
    return wind+induced-np.cross([0.,-omega_rad_s,0.],r)

def section_load(relative_m_s,chord_axis,normal_axis,chord_m,rho,mu,cl,cd,cm=0.):
    ec=np.asarray(chord_axis,dtype=float);en=np.asarray(normal_axis,dtype=float);w=np.asarray(relative_m_s,dtype=float)
    if ec.shape!=(3,) or en.shape!=(3,) or w.shape!=(3,) or not np.all(np.isfinite(np.r_[ec,en,w,chord_m,rho,mu,cl,cd,cm])):raise ValueError('Finite sectional inputs required')
    if not np.allclose(np.array([ec,en])@np.array([ec,en]).T,np.eye(2),atol=1e-10) or chord_m<=0 or rho<=0 or mu<=0 or cd<0:raise ValueError('Invalid frame, dimensions, fluid or drag')
    span=np.cross(ec,en);projected=w-(w@span)*span;speed=float(np.linalg.norm(projected))
    if speed<=1e-12:raise ValueError('Zero section-relative speed: alpha/polar request undefined')
    alpha=float(np.degrees(np.arctan2(projected@en,projected@ec)));drag=projected/speed;lift=np.cross(span,drag);dynamic=.5*rho*speed**2
    force=dynamic*chord_m*(cl*lift+cd*drag)
    # Polar Cm is positive nose-up; with LE->TE x and upper y, this is -span.
    moment=-dynamic*chord_m**2*cm*span
    return {'relative_section_speed_m_s':speed,'alpha_deg':alpha,'reynolds':rho*speed*chord_m/mu,'force_per_span_N_m':force,'pitching_moment_per_span_N':moment}

def shaft_torque(force_N,position_m,couple_Nm=None):
    force=np.asarray(force_N,dtype=float);position=np.asarray(position_m,dtype=float);couple=np.zeros(3) if couple_Nm is None else np.asarray(couple_Nm,dtype=float)
    if force.shape!=(3,) or position.shape!=(3,) or couple.shape!=(3,) or not np.all(np.isfinite(np.r_[force,position,couple])):raise ValueError('Finite SI forces, lever arms and couples required')
    return -float((np.cross(position,force)+couple)[1])
