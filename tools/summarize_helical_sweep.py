"""Collect typed stage evidence for the frozen eleven-case geometric study."""
import csv
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify_helical_candidate import artifact_sha256

STUDY = ROOT/'output/helical_sweeps/20261105'


def read(path):
    return json.loads(path.read_text()) if path.is_file() else None


def collect(case):
    run = case['run']
    blade = ROOT/'output/native_loft_reconstruction'/run
    rotor = ROOT/'output/helical_rotors'/run
    supported = ROOT/'output/helical_supports'/run
    result = read(STUDY/'cases'/run/'result.json') or {}
    native, failure = read(blade/'validation.json'), read(blade/'failure.json')
    envelope, gate = read(blade/'envelope.json'), read(blade/'candidate_verification.json')
    rotation, support = read(rotor/'validation.json'), read(supported/'validation.json')
    coverage, comparison = read(supported/'coverage.json'), read(blade/'comparison.json')
    row = {'run': run, 'kind': case['kind'], **case['parameters'],
        'native_blade_pass': bool(native and native['status'] == 'native_solid_created'),
        'envelope_status': envelope['status'] if envelope else 'not_evaluated',
        'blade_gate_pass': bool(gate and gate['accepted_native_blade_and_radius']),
        'rotor_pass': bool(rotation and rotation['accepted_blades_only_rotor']),
        'supports_pass': bool(support and support['accepted_native_contact_and_nonoverlap']),
        'coverage_pass': bool(coverage and coverage['passed_sampled_interface_coverage']),
        'baseline_reproduction_pass': comparison['passed'] if comparison else None,
        'baseline_max_surface_error_mm': comparison.get('max_distance_mm') if comparison else None,
        'sampled_blade_radius_mm': envelope['sampled_radius_mm'] if envelope else None,
        'blade_radius_upper_mm': envelope['conservative_radius_upper_mm'] if envelope else None,
        'blade_clearance_mm': gate['conservative_clearance_mm'] if gate else None,
        'supported_radius_upper_mm': support.get('conservative_radius_upper_mm') if support else None,
        'supported_clearance_mm': support.get('conservative_radial_clearance_mm') if support else None,
        'supported_body_count': support['body_count'] if support else None,
        'native_fault_count': native['solid']['fault_count'] if native else None,
        'failure_stage': failure['stage'] if failure else None,
        'reason': failure['error'] if failure else None,
        'stages': {s['stage']: {'exit_code': s['exit_code'], 'elapsed_seconds': s['elapsed_seconds']} for s in result.get('stages', [])}}
    if result.get('orchestration_error'):
        row['failure_stage'], row['reason'] = 'orchestration', result['orchestration_error']['message']
    elif not row['reason'] and gate and not row['blade_gate_pass']:
        row['failure_stage'], row['reason'] = 'blade_gate', ', '.join(gate['failures'])
    elif not row['reason']:
        failed = [s for s in result.get('stages', []) if s['exit_code'] != 0]
        if failed:
            stage = failed[-1]
            row['failure_stage'] = stage['stage']
            lines = (ROOT/stage['log']).read_text(encoding='utf-8').splitlines()
            row['reason'] = lines[-1] if lines else 'Stage returned nonzero; inspect its log'
    all_pass = all(row[k] for k in ['native_blade_pass', 'blade_gate_pass', 'rotor_pass', 'supports_pass', 'coverage_pass'])
    if case['kind'] == 'default_baseline':
        all_pass = all_pass and row['baseline_reproduction_pass'] is True
    row['all_requested_geometric_gates_pass'] = bool(all_pass and not row['failure_stage'])
    row['evaluation_status'] = ('pass' if row['all_requested_geometric_gates_pass'] else
                                'failed_or_rejected' if row['failure_stage'] else 'pending')
    if coverage:
        rows = coverage['interfaces']
        row.update(coverage_interface_count=len(rows), coverage_sample_count=sum(r['contact_sample_count'] for r in rows),
                   coverage_min_fraction=min(r['fine_projected_coverage_fraction'] for r in rows),
                   coverage_max_sample_gap_mm=max(r['max_contact_error_mm'] for r in rows))
    row['artifacts'] = {}
    paths = [blade/'reconstructed_blade.SLDPRT', blade/'failed_trial.SLDPRT', blade/'reconstructed_blade.igs',
             blade/'validation.json', blade/'failure.json', blade/'diagnostic_save.json', blade/'guide_validation.json',
             blade/'envelope.json', blade/'candidate_verification.json', blade/'comparison.json',
             rotor/'rotor.SLDPRT', rotor/'validation.json', supported/'rotor_supported.SLDPRT',
             supported/'rotor_supported.igs', supported/'validation.json', supported/'coverage.json',
             supported/'coverage_meshes.npz', supported/'coverage_samples.csv']
    for path in paths:
        if path.is_file():
            row['artifacts'][path.relative_to(ROOT).as_posix()] = artifact_sha256(path)
    return row


def main():
    manifest = read(STUDY/'manifest.json')
    rows = [collect(case) for case in manifest['cases']]
    summary = {'cases': rows, 'manifest_sha256': artifact_sha256(STUDY/'manifest.json'),
               'counts': {'requested': len(rows), 'native_blades': sum(r['native_blade_pass'] for r in rows),
                          'blade_gate_pass': sum(r['blade_gate_pass'] for r in rows),
                          'full_pipeline_pass': sum(r['all_requested_geometric_gates_pass'] for r in rows),
                          'sampled_design_full_pass': sum(r['kind']=='sampled_design' and r['all_requested_geometric_gates_pass'] for r in rows),
                          'native_generation_failures': sum('native_blade' in r['stages'] and not r['native_blade_pass'] for r in rows),
                          'outside_envelope': sum(r['envelope_status']=='outside' for r in rows),
                          'pending': sum(r['evaluation_status'] == 'pending' for r in rows)},
               'scope': 'Geometric feasibility study at eleven frozen inputs. Coupled samples do not isolate parameter causality or certify the continuous domain. No CFD, material strength or physical-performance evaluation.'}
    (STUDY/'results.json').write_text(json.dumps(summary, indent=2))
    columns = [key for key in rows[0] if key not in ['stages', 'artifacts']]
    columns += ['coverage_interface_count', 'coverage_sample_count', 'coverage_min_fraction', 'coverage_max_sample_gap_mm']
    columns = list(dict.fromkeys(columns))
    with (STUDY/'results.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    def link(path, label):
        return f'[{label}]({Path(os.path.relpath(path, STUDY)).as_posix()})'
    def status(row, field, stage):
        return 'Pass' if row[field] else 'Fail' if stage in row['stages'] else '-'
    text = '# Native bounds sweep: geometric evaluation\n\n'
    text += 'Ten frozen sampled designs plus the separately rebuilt original default baseline. '
    text += 'The five continuous controls span both approved endpoints; blade counts are balanced across 2/3/4. '
    text += 'Full pipeline means native blade, radial gate, blade replication, regenerated supports and sampled joint coverage all pass.\n\n'
    counts = summary['counts']
    text += f"**Results:** {counts['requested']} cases attempted, {counts['native_blades']} native blade solids and {counts['full_pipeline_pass']} complete geometric passes. "
    text += f"Native construction failures: {sum(not r['native_blade_pass'] and 'native_blade' in r['stages'] for r in rows)}. Outside-envelope blades: {sum(r['envelope_status']=='outside' for r in rows)}. "
    text += f"Cases awaiting a terminal evaluation: {counts['pending']}.\n\n"
    text += '![Frozen parameter coverage and geometric gate outcomes](overview.png)\n\n'
    text += '| Case | R mm | Phi deg | a | Scale | k_t | N | Blade | Radius | Rotor | Supports | Coverage | Overall |\n'
    text += '| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |\n'
    for row in rows:
        fields = [row['run']]+[f'{row[k]:.5g}' for k in ['guide_radius_mm','total_twist_deg','twist_distribution','chord_scale','thickness_ratio_multiplier','blade_count']]
        fields += [status(row,'native_blade_pass','native_blade'), row['envelope_status'],
                   status(row,'rotor_pass','rotor'), status(row,'supports_pass','supports'), status(row,'coverage_pass','coverage'),row['evaluation_status']]
        text += '| '+' | '.join(fields)+' |\n'
    text += '\n## Verified supported-rotor deliverables\n\n'
    text += '| Case | Blades | Solid bodies | Conservative radial clearance (mm) | Native CAD | IGES |\n'
    text += '| --- | ---: | ---: | ---: | --- | --- |\n'
    for row in rows:
        if row['all_requested_geometric_gates_pass']:
            folder = ROOT/'output/helical_supports'/row['run']
            text += f"| {row['run']} | {row['blade_count']} | {row['supported_body_count']} | {row['supported_clearance_mm']:.9f} | {link(folder/'rotor_supported.SLDPRT', 'SLDPRT')} | {link(folder/'rotor_supported.igs', 'IGES')} |\n"
    text += '\n## Per-case evidence\n\n'
    for row in rows:
        text += f"### {row['run']}\n\n"
        if row['reason']:
            text += f"Stopped at **{row['failure_stage']}**: {row['reason']}.\n\n"
        if row['baseline_reproduction_pass'] is not None:
            text += f"Strict sampled blade reproduction: {'pass' if row['baseline_reproduction_pass'] else 'fail'}, maximum surface difference {row['baseline_max_surface_error_mm']:.12g} mm. Default supports are newly trimmed; full original-support reproduction is not claimed.\n\n"
        if row['blade_radius_upper_mm'] is not None:
            text += f"Blade radius: sampled {row['sampled_blade_radius_mm']:.9f} mm, conservative upper {row['blade_radius_upper_mm']:.9f} mm. "
            text += f"Fixed limit: {manifest['cases'][0].get('outer_radius_limit_mm', 137.9674914715258):.9f} mm.\n\n"
        if row['supported_clearance_mm'] is not None:
            text += f"Supported rotor: {row['supported_body_count']} solids, conservative radial clearance {row['supported_clearance_mm']:.9f} mm.\n\n"
        if row.get('coverage_sample_count'):
            text += f"Coverage: {row['coverage_interface_count']} interfaces, {row['coverage_sample_count']} native points; minimum fine projected coverage {100*row['coverage_min_fraction']:.6f}%.\n\n"
        links = []
        for relative in row['artifacts']:
            path = ROOT/relative
            if path.suffix.lower() in ['.sldprt', '.igs'] or path.name in ['failure.json','comparison.json','coverage.json']:
                links.append(link(path, path.parent.parent.name+'/'+path.name if path.name != 'failed_trial.SLDPRT' else 'Rejected diagnostic part'))
        text += ', '.join(links)+'\n\n'
    text += '## Interpretation and limits\n\n'
    text += 'Inputs are coupled: a failed case does not identify a single failing parameter or a feasible interval. '
    text += 'Construction failures are preserved as diagnostics. Downstream stages are skipped when the source blade is not accepted. '
    text += 'Native generation errors, outside-envelope rejections, support failures and unassessed coverage must not be conflated. '
    text += 'Four exact knot-insertion rounds tighten the radius bound while retaining the same fixed limit and numerical guards. '
    text += 'Dense guide sampling now runs read-only in the native process with unchanged parameters/tolerances; a same-live-guide parity control is recorded in `transport_parity/`.\n\n'
    text += 'During later downstream cases, a guarded temporary [SOLIDWORKS automation batch setting](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISldWorks~CommandInProgress.html) reduces application update overhead. '
    text += 'It changes no geometry or acceptance criteria; its restoration is recorded in `cad_batch_mode.json`.\n\n'
    text += 'These are geometric checks, not CFD, structural strength, manufacturing tolerance or performance predictions. '
    text += 'The native source baseline and previously accepted outputs remain unchanged. See `results.json` for per-case source/output fingerprints and `cases/` for commands, logs and cleanup records.\n'
    (STUDY/'EVALUATION.md').write_text(text, encoding='utf-8')
    print(json.dumps(summary['counts']))


if __name__ == '__main__':
    main()
