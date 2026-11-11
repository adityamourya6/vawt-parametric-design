"""Archive the prescribed independent-fixture development campaign.

python -m aero.run_dms_development NEW_OUTPUT_DIRECTORY
"""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys
from aero.benchmark_polars import NACA0021Fixture
from aero.dms import StraightRotor, straight_dms
from aero.momentum import MODEL, CONTINUOUS_MODEL


def run(destination, closure_model=MODEL, quadrature_order=1, a_max=.95):
    out = Path(destination); out.mkdir(parents=True, exist_ok=False)
    rotor = StraightRotor(.0483, .16258, .02163, 3)
    polars = NACA0021Fixture(); rows = []
    # Density is just a force scale here. Prescribe kinematic viscosity to
    # reproduce Re_D; this is not a reconstruction of tunnel thermodynamics.
    rho = 1.225; wind = 3.1
    cases = [('source_geometry_low_tsr', 2., 1., 1950000., 30),
             ('source_geometry_paper_kappa', 2., 4., 1950000., 30),
             *[(f'development_refine_{n}', 3., 1., 1500000., n) for n in [15,30,60,120]]]
    for name, tsr, kappa, re_d, count in cases:
        mu = rho*wind*(2*rotor.radius_m)/re_d
        result = straight_dms(rotor, polars, wind, tsr, rho=rho, mu=mu,
            streamtubes=count, loading_factor=kappa, closure_model=closure_model,
            quadrature_order=quadrature_order,a_max=a_max)
        result['inputs'] = {'rotor': asdict(rotor), 'wind_m_s': wind, 'tsr': tsr,
            'rho_kg_m3': rho, 'mu_Pa_s': mu, 'reynolds_diameter': re_d,
            'polar_manifest': polars.manifest, 'geometry_source': 'https://doi.org/10.5194/wes-4-653-2019',
            'scope': 'Source straight-rotor dimensions, independent provider polars, prescribed Re. Not an exact reproduction of the published rotor comparisons.'}
        result['source_code_sha256_lf'] = {str(p).replace('\\','/'):hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
            for p in map(Path, ['aero/dms.py','aero/metrics.py','aero/momentum.py','aero/blade_element.py','aero/benchmark_polars.py','aero/run_dms_development.py'])}
        (out/(name+'.json')).write_text(json.dumps(result, indent=2, allow_nan=False))
        rows.append({'case': name, 'status': result['status'], 'streamtubes': count,
            'cp': result['metrics']['cp'] if result['metrics'] else None,
            'last_cell_status': result['cells'][-1]['status'], 'aerodynamic_validated': False})
        (out/'summary.json').write_text(json.dumps(rows,indent=2))
        print(name, result['status'], rows[-1]['cp'], flush=True)
    return rows


if __name__ == '__main__': run(sys.argv[1], CONTINUOUS_MODEL if len(sys.argv)>2 and sys.argv[2]=='continuous' else MODEL)
