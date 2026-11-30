"""QBlade CE free-vortex (LLFVW) runs of the UNH-RVAT rotor through the SIL library.

Each case is a self-contained folder (.sim, .trb, .bld, polar) and is run in
its own subprocess so a library crash cannot contaminate other cases.
Preregistration: output/rotor_validation/20261120/qblade_llfvw/PREREGISTRATION.md
"""
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from ctypes import c_double
from pathlib import Path

QBLADE_DIR = Path(os.environ.get('QBLADE_DIR', r'C:\Users\adity\Downloads\QBladeCE_2.0.9.7_win\QBladeCE_2.0.9.7'))
POLAR = Path('output/qblade_reference/20261111/vendor_export/Polars/NACA_0021_MultiRePolar.plr')
OUTPUT = Path('output/rotor_validation/20261120/qblade_llfvw')
R, H, CHORD, BLADES, PITCH_AXIS = .5, 1., .14, 3, .5
RHO, NU = 1000., 1e-6
DYNSTALL = {'none': 0, 'oye': 1, 'gormont_berg': 2}


def _fmt(value, key, note=''):
    return f'{value!s:<40} {key:<18} - {note}'


def write_case(folder, tsr, speed=1., dynstall='oye', dphi_deg=5., revolutions=12, panels=20,
               stations=None, blades=BLADES, polar=POLAR, store_blade=False, rho=RHO, nu=NU, radius_ref=None,
               airfoil=None, two_point=True, tf_oye=8, vortex_viscosity=800, wake_core=0.05, bound_core=1.0, struts=None,
               gamma_iterations=100, gamma_relaxation=0.4, gamma_epsilon=0.001, vortex_strain=0, near_wake=0.5,
               first_wake_row='1.00', wake_relaxation='1.00'):
    """stations: optional list of (height, chord, radius, twist_deg, circ_deg, p_axis); default RVAT.

    QBlade TWIST sign (verified 2026-11-20 from panel kinematics): positive twist = leading edge outward.
    radius_ref sets TSR and the Cp reference area 2*radius_ref*height (default: max station radius).
    polar/airfoil: polar file and the airfoil file it names (copied to Polars/ and Airfoils/).
    two_point: QBlade 2-point lift/drag (flow-curvature) correction; off for conformally unwrapped polars.
    struts: optional list of dicts {height_blade, height_hub, dist_hub, chord, polar, airfoil} (m, files): one QBlade
    STRUT block per entry, repeated by QBlade on every blade. Format taken from the QBlade CE 2.0.9.7 blade-file
    template (STRUT_X ... END_STRUT_X). None = blades only (the default; byte-identical to earlier cases).
    """
    folder = Path(folder)
    polar = Path(polar)
    airfoil = Path(airfoil) if airfoil else POLAR.parent.parent/'Airfoils'/'NACA_0021.afl'
    (folder/'Polars').mkdir(parents=True, exist_ok=True)
    shutil.copyfile(polar, folder/'Polars'/polar.name)
    (folder/'Airfoils').mkdir(exist_ok=True)
    shutil.copyfile(airfoil, folder/'Airfoils'/airfoil.name)
    POLAR_NAME = polar.name
    if stations is None:
        stations = [(z, CHORD, R, 0., 0., PITCH_AXIS) for z in (0., H)]
    radius_ref = radius_ref or max(s[2] for s in stations)
    height = max(s[0] for s in stations)
    omega = tsr*speed/radius_ref
    rpm = omega*60/(2*math.pi)
    dt = math.radians(dphi_deg)/omega
    steps = int(round(revolutions*360/dphi_deg))
    bld = ['QBlade VAWT blade written by aero/rvat_qblade.py', 'RVAT_BLADE OBJECTNAME', 'VAWT ROTORTYPE',
           'false INVERTEDFOILS', f'{blades} NUMBLADES',
           'HEIGHT_[m] CHORD_[m] RADIUS_[m] OFFSET_Y_[m] TWIST_[deg] CIRCANGLE_[deg] P_AXIS_Y_[-] POLAR_FILE']
    extra = {}
    for st in stations:
        z, chord, radius, twist, circ, paxis = st[:6]
        name = POLAR_NAME
        if len(st) > 6:   # per-station (polar_path, airfoil_path); each polar gets its own airfoil file
            p, a = Path(st[6][0]), Path(st[6][1])
            key = str(p)
            if key not in extra:
                tag = f'p{len(extra)}'
                text = p.read_text().splitlines()
                text = [f'{"../Airfoils/"+tag+".afl":<70} FOILNAME           - airfoil file' if 'FOILNAME' in l else l
                        for l in text]
                (folder/'Polars'/f'{tag}_{p.name}').write_text('\n'.join(text)+'\n')
                shutil.copyfile(a, folder/'Airfoils'/f'{tag}.afl')
                extra[key] = f'{tag}_{p.name}'
            name = extra[key]
        bld.append(f'{z:.6f} {chord:.6f} {radius:.6f} 0.00000 {twist:.4f} {circ:.4f} {paxis:.5f} Polars/{name}')
    for k, st in enumerate(struts or [], 1):
        sp, sa = Path(st['polar']), Path(st['airfoil'])
        text = [f'{"../Airfoils/strut"+str(k)+".afl":<70} FOILNAME           - airfoil file' if 'FOILNAME' in l else l
                for l in sp.read_text().splitlines()]
        (folder/'Polars'/f'strut{k}_{sp.name}').write_text('\n'.join(text)+'\n')
        shutil.copyfile(sa, folder/'Airfoils'/f'strut{k}.afl')
        bld += [f'STRUT_{k}', _fmt(f'strut{k}', 'NAME_STR'), _fmt(f"{st['chord']:.6f}", 'CHORDHUB_STR'),
                _fmt(f"{st['chord']:.6f}", 'CHORDBLD_STR'), _fmt(0, 'ANGLE_STR'),
                _fmt(f"{st['height_blade']:.6f}", 'HGTBLD_STR'), _fmt(f"{st['height_hub']:.6f}", 'HGTHUB_STR'),
                _fmt(f"{st['dist_hub']:.6f}", 'DSTHUB_STR'), _fmt(0.5, 'PAXISHUB_STR'), _fmt(0.5, 'PAXISBLD_STR'),
                _fmt(f'Polars/strut{k}_{sp.name}', 'POLAR_STR'), f'END_STRUT_{k}']
    (folder/'rvat.bld').write_text('\n'.join(bld)+'\n')
    trb = ['----------------------------------------QBlade Turbine Definition File----------------------------------------------',
           '', '----------------------------------------Object Name-----------------------------------------------------------------',
           _fmt('RVAT', 'OBJECTNAME'),
           '----------------------------------------Rotor Definition------------------------------------------------------------',
           _fmt('./rvat.bld', 'BLADEFILE'), _fmt(1, 'TURBTYPE'), _fmt(blades, 'NUMBLADES'), _fmt(0, 'ROTORCONFIG'),
           _fmt(0, 'ROTATIONALDIR'), _fmt(1, 'DISCTYPE'), _fmt(panels, 'NUMPANELS'),
           _fmt(10, 'NUMSTRUTPANELS'), _fmt(0, 'ISSTRUTLIFT'),
           '----------------------------------------Turbine Geometry Parameters-------------------------------------------------',
           _fmt(0, 'OVERHANG'), _fmt(0, 'SHAFTTILT'), _fmt(0, 'ROTORCONE'), _fmt(f'{5*height:.4f}', 'CLEARANCE'),
           _fmt(0, 'XTILT'), _fmt(0, 'YTILT'), _fmt(f'{5*height:.4f}', 'TOWERHEIGHT'), _fmt(0.001, 'TOWERTOPRAD'),
           _fmt(0.001, 'TOWERBOTRAD'),
           '----------------------------------------Aerodynamic Models----------------------------------------------------------',
           _fmt(DYNSTALL[dynstall], 'DYNSTALLTYPE'), _fmt(tf_oye, 'TF_OYE'), _fmt(6, 'AM_GB'), _fmt(3, 'TF_ATE'), _fmt(2, 'TP_ATE'),
           _fmt(1 if two_point else 0, '2PLIFTDRAG'), _fmt(0, 'HIMMELSKAMP'), _fmt(0, 'TOWERSHADOW'), _fmt(0, 'TOWERDRAG'),
           '----------------------------------------Wake Type------------------------------------------------------------------',
           _fmt(0, 'WAKETYPE'),
           '----------------------------------------Vortex Wake Parameters------------------------------------------------------',
           _fmt(0, 'WAKEINTTYPE'), _fmt(1, 'WAKEROLLUP'), _fmt(1, 'TRAILINGVORT'), _fmt(1, 'SHEDVORT'),
           _fmt(0, 'CONVECTIONTYPE'), _fmt(wake_relaxation, 'WAKERELAXATION'), _fmt(first_wake_row, 'FIRSTWAKEROW'),
           _fmt(200000, 'MAXWAKESIZE'), _fmt(100, 'MAXWAKEDIST'), _fmt(0.001, 'WAKEREDUCTION'),
           _fmt(0, 'WAKELENGTHTYPE'), _fmt(1000000, 'CONVERSIONLENGTH'), _fmt(near_wake, 'NEARWAKELENGTH'),
           _fmt(2, 'ZONE1LENGTH'), _fmt(4, 'ZONE2LENGTH'), _fmt(6, 'ZONE3LENGTH'),
           _fmt(2, 'ZONE1FACTOR'), _fmt(2, 'ZONE2FACTOR'), _fmt(2, 'ZONE3FACTOR'),
           '----------------------------------------Vortex Core Parameters------------------------------------------------------',
           _fmt(bound_core, 'BOUNDCORERADIUS'), _fmt(wake_core, 'WAKECORERADIUS'), _fmt(vortex_viscosity, 'VORTEXVISCOSITY'),
           _fmt(vortex_strain, 'VORTEXSTRAIN'), _fmt(20, 'MAXSTRAIN'),
           '----------------------------------------Gamma Iteration Parameters--------------------------------------------------',
           _fmt(gamma_relaxation, 'GAMMARELAXATION'), _fmt(gamma_epsilon, 'GAMMAEPSILON'), _fmt(gamma_iterations, 'GAMMAITERATIONS'),
           '----------------------------------------Unsteady BEM Parameters------------------------------------------------------',
           _fmt(12, 'POLARDISC'), _fmt(0, 'BEMTIPLOSS'), _fmt(0, 'BEMSPEEDUP'),
           '----------------------------------------Structural Model-------------------------------------------------------------',
           _fmt('', 'STRUCTURALFILE'), _fmt(0, 'GEOMSTIFFNESS'),
           '----------------------------------------Turbine Controller-----------------------------------------------------------',
           _fmt(0, 'CONTROLLERTYPE'), _fmt('', 'CONTROLLERFILE'), _fmt('', 'PARAMETERFILE')]
    (folder/'rvat.trb').write_text('\n'.join(trb)+'\n')
    sim = ['----------------------------------------QBlade Simulation Definition File------------------------------------------',
           '', '----------------------------------------Object Name-----------------------------------------------------------------',
           _fmt('RVAT_SIM', 'OBJECTNAME'), _fmt(0, 'ISOFFSHORE'), 'TURB_1',
           _fmt('./rvat.trb', 'TURBFILE'), _fmt('RVAT', 'TURBNAME'), _fmt(0, 'INITIAL_YAW'), _fmt(0, 'INITIAL_PITCH'),
           _fmt(0, 'INITIAL_AZIMUTH'), _fmt(1, 'STRSUBSTEP'), _fmt(0, 'RELAXSTEPS'), _fmt(1, 'PRESCRIBETYPE'),
           _fmt(f'{rpm:.6f}', 'RPMPRESCRIBED'), _fmt(5, 'STRITERATIONS'), _fmt(0, 'MODNEWTONITER'),
           _fmt(1, 'INCLUDEAERO'), _fmt(0, 'INCLUDEHYDRO'),
           *[_fmt(0, k) for k in ('GLOBPOS_X', 'GLOBPOS_Y', 'GLOBPOS_Z', 'GLOBROT_X', 'GLOBROT_Y', 'GLOBROT_Z')],
           *[_fmt('', k) for k in ('EVENTFILE', 'LOADINGFILE', 'SIMFILE', 'MOTIONFILE')],
           *[_fmt(0, k) for k in ('FLOAT_SURGE', 'FLOAT_SWAY', 'FLOAT_HEAVE', 'FLOAT_ROLL', 'FLOAT_PITCH', 'FLOAT_YAW')],
           'END_TURB_1',
           _fmt(f'{dt:.8f}', 'TIMESTEP'), _fmt(steps, 'NUMTIMESTEPS'), _fmt(0, 'RAMPUP'), _fmt(0, 'ADDDAMP'),
           _fmt(100, 'ADDDAMPFACTOR'), _fmt(0, 'WAKEINTERACTION'),
           _fmt(0, 'WNDTYPE'), _fmt('', 'WNDNAME'), _fmt(0, 'STITCHINGTYPE'), _fmt('true', 'WINDAUTOSHIFT'),
           _fmt(0, 'SHIFTTIME'), _fmt(f'{speed:.6f}', 'MEANINF'), _fmt(0, 'HORANGLE'), _fmt(0, 'VERTANGLE'),
           _fmt(0, 'PROFILETYPE'), _fmt(0, 'SHEAREXP'), _fmt(0.01, 'ROUGHLENGTH'), _fmt(0, 'DIRSHEAR'),
           _fmt(f'{5.5*height:.3f}', 'REFHEIGHT'), _fmt('false', 'GROUNDEFFECT'),
           _fmt(100, 'WATERDEPTH'), _fmt('', 'WAVEFILE'), _fmt(1, 'WAVESTRETCHING'),
           _fmt('', 'MOORINGSYSTEM'), _fmt(0, 'DWMSUMTYPE'),
           _fmt(f'{rho:.5f}', 'DENSITYAIR'), _fmt(f'{nu:.9f}', 'VISCOSITYAIR'),
           _fmt('1025.0', 'DENSITYWATER'), _fmt('0.000001307', 'VISCOSITYWATER'), _fmt('9.80665', 'GRAVITY'),
           _fmt(0, 'STOREFROM'), _fmt('false', 'STOREREPLAY'), _fmt('true', 'STOREAERO'),
           _fmt('true' if store_blade else 'false', 'STOREBLADE'),
           _fmt('false', 'STORESTRUCT'), _fmt('true', 'STORESIM'), _fmt('false', 'STOREHYDRO'),
           _fmt('false', 'STORECONTROLLER'), _fmt('false', 'STOREDWM'), _fmt('', 'FILTERFILE'),
           _fmt('false', 'CALCMODAL'), _fmt('false', 'USEMBC'), _fmt(0, 'MINFREQ'), _fmt(0, 'DELTAFREQ'), _fmt(100, 'NUMFREQ')]
    (folder/'rvat.sim').write_text('\n'.join(sim)+'\n')
    case = {'tsr': tsr, 'radius_ref_m': radius_ref, 'height_m': height, 'blades': blades, 'area_m2': 2*radius_ref*height, 'rho_kg_m3': rho, 'nu_m2_s': nu, 'speed_m_s': speed, 'dynstall': dynstall, 'dphi_deg': dphi_deg,
            'revolutions': revolutions, 'panels': panels, 'rpm': rpm, 'timestep_s': dt, 'steps': steps,
            'steps_per_rev': int(round(360/dphi_deg)), 'two_point': two_point, 'tf_oye': tf_oye,
            'vortex_viscosity': vortex_viscosity, 'wake_core': wake_core, 'bound_core': bound_core,
            'gamma_iterations': gamma_iterations, 'gamma_relaxation': gamma_relaxation, 'gamma_epsilon': gamma_epsilon,
            'vortex_strain': vortex_strain, 'near_wake': near_wake, 'first_wake_row': first_wake_row,
            'wake_relaxation': wake_relaxation}
    if struts:
        case['struts'] = [{k: (str(v) if k in ('polar', 'airfoil') else v) for k, v in st.items()} for st in struts]
    (folder/'case.json').write_text(json.dumps(case, indent=1)+'\n')
    return case


def _worker(folder):
    """Runs inside a subprocess: load the sim, step it, record Cp per step."""
    folder = Path(folder).resolve()
    sys.path.insert(0, str(QBLADE_DIR/'SIL_Interface'))
    os.environ['PATH'] = str(QBLADE_DIR)+';'+os.environ.get('PATH', '')
    from QBladeLibrary import QBladeLibrary
    case = json.loads((folder/'case.json').read_text())
    os.chdir(folder)
    lib = QBladeLibrary(str(QBLADE_DIR/'QBladeCE_2.0.9.7.dll'))
    # OpenCL device: 0 = CPU (OpenMP), 1 = AMD integrated GPU (used for all runs up to 2026-11-21), 2 = NVIDIA RTX 3060.
    lib.createInstance(int(os.environ.get('QBLADE_DEVICE', '1')), 32)
    lib.setLogFile(b'qblade.log')
    lib.loadSimDefinition(b'rvat.sim')
    lib.initializeSimulation()
    for i in range(case['steps']):
        if not lib.advanceTurbineSimulation():
            raise RuntimeError(f'QBlade step {i} failed')
    lib.exportResults(0, b'./', b'results', b'')
    lib.unload()
    write_history(folder)


def run_case(folder, timeout=3600, device=None):
    """device: OpenCL device for this case (see _worker); None keeps QBLADE_DEVICE / the default."""
    started = time.time()
    env = None if device is None else {**os.environ, 'QBLADE_DEVICE': str(device)}
    proc = subprocess.run([sys.executable, '-I', '-c',
                           f'import sys; sys.path.insert(0, {str(Path.cwd())!r}); '
                           f'from aero.rvat_qblade import _worker; _worker({str(folder)!r})'],
                          capture_output=True, text=True, timeout=timeout, env=env)
    (Path(folder)/'worker.log').write_text(proc.stdout+'\n--- stderr ---\n'+proc.stderr)
    return {'returncode': proc.returncode, 'wall_s': time.time()-started}


KEEP = {'Time~[s]': 'time_s', 'Azimuthal~Angle~BLD_1~[deg]': 'azimuth_deg',
        'Momentary~Power~Coefficient~[-]': 'cp_qblade', 'Momentary~Aerodynamic~Power~[W]': 'power_W',
        'Abs~Inflow~Vel.~at~Hub~[m/s]': 'inflow_m_s', 'Number~of~Gamma~Iterations~[-]': 'gamma_iterations'}


def write_history(folder):
    """Slim per-step history from QBlade's full export (the export itself is not archived)."""
    lines = (Path(folder)/'results.txt').read_text().splitlines()
    header = lines[2].split()
    index = [header.index(k) for k in KEEP]
    rows = [[float(r.split()[i]) for i in index] for r in lines[3:] if r.strip()]
    with (Path(folder)/'history.csv').open('w', newline='') as f:
        w = csv.writer(f); w.writerow(KEEP.values()); w.writerows(rows)


def window_means(folder):
    """Mean Cp, own definition P/(0.5 rho D H U^3), over the last 3 and previous 3 revolutions."""
    case = json.loads((Path(folder)/'case.json').read_text())
    rows = list(csv.DictReader((Path(folder)/'history.csv').open()))
    cp = [float(r['power_W'])/(.5*case.get('rho_kg_m3', RHO)*case.get('area_m2', 2*R*H)*case['speed_m_s']**3) for r in rows]
    cpq = [float(r['cp_qblade']) for r in rows]
    n = case['steps_per_rev']*3
    mean = lambda v: sum(v)/len(v)
    return {'cp_last3': mean(cp[-n:]), 'cp_prev3': mean(cp[-2*n:-n]),
            'cp_change': mean(cp[-n:])-mean(cp[-2*n:-n]), 'cp_qblade_last3': mean(cpq[-n:]),
            'max_gamma_iterations': max(float(r['gamma_iterations']) for r in rows)}


TSRS = (1.0, 1.3, 1.6, 1.9, 2.2, 2.5, 2.8)
PEAK_TSR = 1.9


def case_name(dynstall, tsr, dphi=5., revs=12):
    tag = '' if (dphi, revs) == (5., 12) else f'_d{dphi:g}_r{revs}'
    return f'{dynstall}_tsr{tsr:.1f}{tag}'


def campaign(output=OUTPUT):
    """Run every preregistered case that has no history yet."""
    plan = [(d, t, 5., 12) for d in ('oye', 'none', 'gormont_berg') for t in TSRS]
    plan.append(('oye', PEAK_TSR, 2.5, 16))
    log = []
    for dynstall, tsr, dphi, revs in plan:
        folder = output/'cases'/case_name(dynstall, tsr, dphi, revs)
        if (folder/'history.csv').exists():
            continue
        write_case(folder, tsr, dynstall=dynstall, dphi_deg=dphi, revolutions=revs)
        log.append({'case': folder.name, **run_case(folder)})
        print(log[-1], flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
    return log


def evaluate(output=OUTPUT):
    from aero.rvat_validation import load_curve
    measured = load_curve('1.0')
    def nearest(tsr):
        return min(measured, key=lambda p: abs(p['tsr']-tsr))
    configs = {}
    for dynstall in ('oye', 'none', 'gormont_berg'):
        points = []
        for tsr in TSRS:
            folder = output/'cases'/case_name(dynstall, tsr)
            m = nearest(tsr)
            entry = {'tsr': tsr, 'measured_tsr': m['tsr'], 'measured_cp': m['cp'],
                     'measured_unc': m['cp_expanded_uncertainty']}
            if (folder/'history.csv').exists():
                entry.update(window_means(folder))
            else:
                entry['cp_last3'] = None
            points.append(entry)
        configs[dynstall] = points
    primary = configs['oye']
    complete = all(p['cp_last3'] is not None for p in primary)
    gates = {'all_runs_complete': complete}
    if complete:
        peak = max(primary, key=lambda p: p['cp_last3'])
        fine = window_means(output/'cases'/case_name('oye', PEAK_TSR, 2.5, 16))
        base = next(p for p in primary if p['tsr'] == PEAK_TSR)
        gates.update({
            'g1_periodic_all': all(abs(p['cp_change']) <= .01 for p in primary),
            'g1_refinement_at_peak': abs(fine['cp_last3']-base['cp_last3']) <= .02,
            'g2_peak_tsr_within_0p3': abs(peak['tsr']-PEAK_TSR) <= .3 + 1e-9,
            'g3_peak_cp_in_0p25_0p40': .25 <= peak['cp_last3'] <= .40,
            'g4_shape_ends_below_peak': all(peak['cp_last3']-p['cp_last3'] >= .08
                                            for p in primary if p['tsr'] in (1.0, 2.8))})
        gates['all_gates_pass'] = all(gates.values())
        gates['predicted_peak'] = {'tsr': peak['tsr'], 'cp': peak['cp_last3']}
        gates['refinement'] = {'base_cp': base['cp_last3'], 'fine_cp': fine['cp_last3'],
                               'fine_change': fine['cp_change']}
    result = {'study': 'rvat_qblade_llfvw_v1', 'preregistration': 'PREREGISTRATION.md',
              'qblade': {'dir': str(QBLADE_DIR), 'dll_sha256': hashlib.sha256(
                  (QBLADE_DIR/'QBladeCE_2.0.9.7.dll').read_bytes()).hexdigest()},
              'polar_sha256': hashlib.sha256(POLAR.read_bytes()).hexdigest(),
              'configs': configs, 'gates': gates}
    (output/'results.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


def plot(result, output=OUTPUT):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from aero.rvat_validation import load_curve
    meas = [p for p in load_curve('1.0') if p['tsr'] >= .65]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.errorbar([p['tsr'] for p in meas], [p['cp'] for p in meas], yerr=[p['cp_expanded_uncertainty'] for p in meas],
                color='k', marker='.', lw=1, capsize=2, label='Measured UNH-RVAT, 1.0 m/s')
    labels = {'oye': ('C0', 'LLFVW + OYE dyn. stall (primary)'), 'none': ('C1', 'LLFVW, no dyn. stall'),
              'gormont_berg': ('C2', 'LLFVW + Gormont-Berg')}
    for key, points in result['configs'].items():
        ok = [p for p in points if p['cp_last3'] is not None]
        ax.plot([p['tsr'] for p in ok], [p['cp_last3'] for p in ok], '-o', color=labels[key][0], ms=4,
                label=labels[key][1], lw=1.5 if key == 'oye' else 1)
    amendment = output/'amendment_24rev'/'summary.json'
    if amendment.exists():
        data = json.loads(amendment.read_text())
        ax.plot([float(t) for t in data], [v['cp_last3'] for v in data.values()], '--', color='C0', lw=1,
                label='Post-hoc amendment: OYE, 24 revolutions')
    ax.axhspan(.25, .40, xmin=0, xmax=1, color='C0', alpha=.07, label='Preregistered peak-Cp band')
    ax.set_xlabel('TSR'); ax.set_ylabel('Cp (blade-only model vs whole-rotor measurement)')
    ax.grid(alpha=.3); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(output/'comparison.png', dpi=140); plt.close(fig)


OUTPUT_U06 = Path('output/rotor_validation/20261120/qblade_llfvw_u0p6')
U06_REVS = 24
U06_PEAK_MEASURED_TSR = 2.0
U10_PEAK_24REV = OUTPUT/'amendment_24rev'/'summary.json'


def campaign_u06(output=OUTPUT_U06):
    """Preregistered 0.6 m/s cases (see qblade_llfvw_u0p6/PREREGISTRATION.md)."""
    plan = [(t, 5.) for t in TSRS] + [(PEAK_TSR, 2.5)]
    for tsr, dphi in plan:
        folder = output/'cases'/case_name('oye', tsr, dphi, U06_REVS)
        if (folder/'history.csv').exists():
            continue
        write_case(folder, tsr, speed=.6, dynstall='oye', dphi_deg=dphi, revolutions=U06_REVS)
        print({'case': folder.name, **run_case(folder)}, flush=True)
        for leftover in ('results.txt',):
            (folder/leftover).unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)


def evaluate_u06(output=OUTPUT_U06):
    from aero.rvat_validation import load_curve
    measured = load_curve('0.6')
    points = []
    for tsr in TSRS:
        m = min(measured, key=lambda p: abs(p['tsr']-tsr))
        folder = output/'cases'/case_name('oye', tsr, 5., U06_REVS)
        entry = {'tsr': tsr, 'measured_tsr': m['tsr'], 'measured_cp': m['cp'], 'measured_unc': m['cp_expanded_uncertainty']}
        entry.update(window_means(folder) if (folder/'history.csv').exists() else {'cp_last3': None})
        points.append(entry)
    gates = {'all_runs_complete': all(p['cp_last3'] is not None for p in points)}
    if gates['all_runs_complete']:
        peak = max(points, key=lambda p: p['cp_last3'])
        fine = window_means(output/'cases'/case_name('oye', PEAK_TSR, 2.5, U06_REVS))
        base = next(p for p in points if p['tsr'] == PEAK_TSR)
        u10_peak = max(v['cp_last3'] for v in json.loads(U10_PEAK_24REV.read_text()).values())
        gates.update({
            'g1_periodic_all': all(abs(p['cp_change']) <= .01 for p in points),
            'g1_refinement_at_1p9': abs(fine['cp_last3']-base['cp_last3']) <= .02,
            'g2_peak_tsr_within_0p3': abs(peak['tsr']-U06_PEAK_MEASURED_TSR) <= .3 + 1e-9,
            'g3_peak_cp_in_0p22_0p38': .22 <= peak['cp_last3'] <= .38,
            'g4_shape_ends_below_peak': all(peak['cp_last3']-p['cp_last3'] >= .08 for p in points if p['tsr'] in (1.0, 2.8)),
            'g5_peak_below_1p0_m_s_peak': peak['cp_last3'] < u10_peak})
        gates['all_gates_pass'] = all(gates.values())
        gates['predicted_peak'] = {'tsr': peak['tsr'], 'cp': peak['cp_last3']}
        gates['u10_peak_24rev'] = u10_peak
        gates['refinement'] = {'base_cp': base['cp_last3'], 'fine_cp': fine['cp_last3'], 'fine_change': fine['cp_change']}
    result = {'study': 'rvat_qblade_llfvw_u0p6_v1', 'preregistration': 'PREREGISTRATION.md',
              'speed_m_s': .6, 'revolutions': U06_REVS, 'points': points, 'gates': gates}
    (output/'results.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


def plot_u06(result, output=OUTPUT_U06):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from aero.rvat_validation import load_curve
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    u10 = json.loads(U10_PEAK_24REV.read_text())
    for speed, color in (('0.6', 'k'), ('1.0', '0.6')):
        meas = [p for p in load_curve(speed) if p['tsr'] >= .65]
        ax.errorbar([p['tsr'] for p in meas], [p['cp'] for p in meas], yerr=[p['cp_expanded_uncertainty'] for p in meas],
                    color=color, marker='.', lw=1, capsize=2, label=f'Measured UNH-RVAT, {speed} m/s')
    ok = [p for p in result['points'] if p['cp_last3'] is not None]
    ax.plot([p['tsr'] for p in ok], [p['cp_last3'] for p in ok], '-o', color='C0', ms=4, label='LLFVW + OYE, 0.6 m/s (this test)')
    ax.plot([float(t) for t in u10], [v['cp_last3'] for v in u10.values()], '--', color='C0', alpha=.5, lw=1,
            label='LLFVW + OYE, 1.0 m/s (24 rev)')
    ax.axhspan(.22, .38, color='C0', alpha=.07, label='Preregistered peak-Cp band (0.6 m/s)')
    ax.set_xlabel('TSR'); ax.set_ylabel('Cp (blade-only model vs whole-rotor measurement)')
    ax.grid(alpha=.3); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(output/'comparison.png', dpi=140); plt.close(fig)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'campaign_u06':
    campaign_u06()
    plot_u06(evaluate_u06())

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'campaign':
    campaign()
    plot(evaluate())

if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'smoke':
    folder = OUTPUT/'smoke'
    print(write_case(folder, float(sys.argv[2]), revolutions=4))
    print(run_case(folder))
    print(window_means(folder))
