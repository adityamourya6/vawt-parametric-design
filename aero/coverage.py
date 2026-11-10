"""Uninduced kinematic coverage; no momentum/force or stall model."""
import numpy as np
from aero.blade_element import rotation


def operating_coverage(geometry, winds=(4., 6., 8.), tsrs=(.5, 1., 1.5, 2., 2.5, 3., 3.5, 4.),
                       azimuth_count=360, rho=1.225, mu=1.81e-5, motion_sign=1):
    if type(azimuth_count) is not int or azimuth_count < 12:
        raise ValueError('At least 12 azimuth samples required')
    if not winds or not tsrs or not np.all(np.isfinite([*winds, *tsrs, rho, mu])):
        raise ValueError('Finite operating conditions required')
    if min(winds) <= 0 or min(tsrs) < 0 or rho <= 0 or mu <= 0:
        raise ValueError('Invalid operating conditions')
    if type(motion_sign) is not int or motion_sign not in (-1, 1):
        raise ValueError('motion_sign must be +1 or -1 relative to positive CAD phase')
    phases = np.arange(azimuth_count) * 2*np.pi/azimuth_count
    rotations = np.array([rotation(a) for a in phases])
    records = []
    for wind in winds:
        for tsr in tsrs:
            omega = motion_sign*tsr*wind/geometry['reference_geometry']['radius_m']
            reynolds, angles = [], []
            undefined = 0
            for station in geometry['stations']:
                positions = rotations @ np.array(station['quarter_chord_m'])
                ec = rotations @ np.array(station['strip_frame']['chord'])
                en = rotations @ np.array(station['strip_frame']['normal'])
                velocities = np.array([wind, 0., 0.]) - np.cross([0., -omega, 0.], positions)
                wc = np.sum(velocities*ec, axis=1); wn = np.sum(velocities*en, axis=1)
                speed = np.hypot(wc, wn)
                valid = speed > 1e-12
                undefined += int(np.count_nonzero(~valid))
                reynolds.extend((rho*speed*station['shape']['chord_m']/mu).tolist())
                angles.extend(np.degrees(np.arctan2(wn[valid], wc[valid])).tolist())
            a = np.array(angles)
            records.append({'wind_m_s': float(wind), 'tsr': float(tsr), 'omega_rad_s': float(omega),
                'reynolds_min': float(min(reynolds)), 'reynolds_max': float(max(reynolds)),
                'alpha_min_deg': float(min(a)), 'alpha_max_deg': float(max(a)),
                'fraction_abs_alpha_over_20_deg': float(np.mean(np.abs(a) > 20)),
                'undefined_alpha_samples': undefined, 'defined_alpha_samples': len(a)})
    return {'model': 'uninduced_quarter_chord_kinematics_v1', 'rho_kg_m3': rho, 'mu_Pa_s': mu,
        'motion_sign_relative_to_positive_CAD_phase': motion_sign,
        'azimuth_samples': azimuth_count, 'blade_phase_policy': 'One full revolution of one blade; other blades phase-shift the same sampled cycle',
        'scope': 'Sampled zero-induction estimates, not bounds on induced flow or predictions of forces/power. Fractions are uniform station/azimuth sample counts, not energy weights.',
        'operating_conditions_status': 'Provisional campaign from the evaluator plan; no physical operating-point approval inferred',
        'records': records}


def export_coverage(source, destination, motion_sign=1):
    import hashlib
    import json
    from pathlib import Path
    out = Path(destination); out.mkdir(parents=True, exist_ok=False)
    summary = []
    for path in sorted(Path(source).glob('doe*.json')):
        result = operating_coverage(json.loads(path.read_text()), motion_sign=motion_sign)
        result['case'] = path.stem
        result['source_geometry'] = path.as_posix()
        result['source_geometry_sha256_lf'] = hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
        (out/(path.stem+'.json')).write_text(json.dumps(result, indent=2))
        rows = result['records']
        summary.append({'case': path.stem, 'reynolds_min': min(r['reynolds_min'] for r in rows),
            'reynolds_max': max(r['reynolds_max'] for r in rows),
            'alpha_min_deg': min(r['alpha_min_deg'] for r in rows),
            'alpha_max_deg': max(r['alpha_max_deg'] for r in rows),
            'fraction_abs_alpha_over_20_min': min(r['fraction_abs_alpha_over_20_deg'] for r in rows),
            'fraction_abs_alpha_over_20_max': max(r['fraction_abs_alpha_over_20_deg'] for r in rows)})
    (out/'summary.json').write_text(json.dumps(summary, indent=2))
    return summary


if __name__ == '__main__':
    import sys
    export_coverage(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 1)
