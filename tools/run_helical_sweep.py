"""Run frozen study cases serially; retain stage failures and owned diagnostics."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256

STUDY = ROOT/'output/helical_sweeps/20261105'


def documents(app):
    result = []
    doc = get0(app, 'GetFirstDocument')
    while doc is not None:
        result.append({'title': get0(doc, 'GetTitle'), 'path': get0(doc, 'GetPathName'), 'dirty': bool(get0(doc, 'GetSaveFlag'))})
        doc = get0(doc, 'GetNext')
    return result


def cleanup(app, before, run, folder, phase):
    """Close only documents created by this case; never save reference work."""
    old = {(r['title'], r['path']) for r in before}
    after = documents(app)
    closed = []
    for row in after:
        if (row['title'], row['path']) in old:
            continue
        path = Path(row['path']) if row['path'] else None
        owned_saved = path is not None and (run in path.parts or path.name == 'reference_inspection.SLDPRT') and path.is_relative_to(ROOT/'output')
        # Before/after inventory identifies fresh unsaved generated parts.
        owned_unsaved = not row['path'] and row['title'].startswith('Part') and row['title'][4:].isdigit()
        if (owned_saved and (not row['dirty'] or path.name == 'reference_inspection.SLDPRT')) or owned_unsaved:
            app.CloseDoc(row['path'] or row['title'])
            closed.append(row)
    index = 1
    while (folder/f'cleanup_{phase}_{index:02}.json').exists():
        index += 1
    (folder/f'cleanup_{phase}_{index:02}.json').write_text(json.dumps({'before': before, 'closed': closed, 'after': documents(app)}, indent=2))


def save_failed_downstream(app, before, folder, stage):
    old = {(r['title'], r['path']) for r in before}
    records = []
    for row in documents(app):
        if row['path'] or (row['title'], row['path']) in old or not row['title'].startswith('Part') or not row['title'][4:].isdigit():
            continue
        doc = app.GetOpenDocumentByName(row['title'])
        target = folder/'diagnostics'/f"{stage}_{row['title']}.SLDPRT"
        target.parent.mkdir(exist_ok=True)
        if target.exists():
            raise FileExistsError(target)
        errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        ok = bool(doc.Extension.SaveAs(str(target), 0, 1, win32.VARIANT(pythoncom.VT_DISPATCH, None), errors, warnings))
        records.append({'path': target.relative_to(ROOT).as_posix(), 'saved': ok, 'errors': errors.value,
                        'warnings': warnings.value, 'sha256': artifact_sha256(target) if target.exists() else None})
    (folder/f'{stage}_diagnostics.json').write_text(json.dumps(records, indent=2))


def save_failed_trial(app, run):
    out = ROOT/'output/native_loft_reconstruction'/run
    log = out/'build.log'
    if not log.exists():
        return
    titles = [line.split('|', 1)[1] for line in log.read_text().splitlines() if line.startswith('NEW_PART|')]
    doc = app.ActiveDoc
    if not titles or doc is None or get0(doc, 'GetTitle') != titles[-1] or get0(doc, 'GetPathName'):
        return
    target = out/'failed_trial.SLDPRT'
    if target.exists():
        raise FileExistsError(target)
    errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    ok = bool(doc.Extension.SaveAs(str(target), 0, 1, win32.VARIANT(pythoncom.VT_DISPATCH, None), errors, warnings))
    record = {'saved': ok, 'save_errors': errors.value, 'save_warnings': warnings.value,
              'scope': 'Owned failed native trial saved as diagnostic; not an accepted solid.'}
    if target.exists():
        record['sha256'] = artifact_sha256(target)
    (out/'diagnostic_save.json').write_text(json.dumps(record, indent=2))


def run_case(case, phase):
    run = case['run']
    folder = STUDY/'cases'/run
    folder.mkdir(parents=True, exist_ok=True)
    result_path = folder/'result.json'
    result = json.loads(result_path.read_text()) if result_path.exists() else {
        'run': run, 'kind': case['kind'], 'parameters': case['parameters'],
        'input_sha256': artifact_sha256(ROOT/case['input_file']), 'stages': []}
    if result['input_sha256'] != artifact_sha256(ROOT/case['input_file']):
        raise ValueError('Frozen input changed')
    def persist():
        result_path.write_text(json.dumps(result, indent=2))
    def execute(label, script, *args):
        previous = next((s for s in result['stages'] if s['stage'] == label), None)
        if previous:
            return previous['exit_code'] == 0
        target = folder/f'{label}.log'
        if target.exists():
            raise FileExistsError(f'Unrecorded stage log: {target}')
        command = [sys.executable, '-u', str(ROOT/'tools'/script), *map(str, args)]
        print('START', run, label, flush=True)
        start = time.monotonic()
        with target.open('w', encoding='utf-8') as stream:
            completed = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        result['stages'].append({'stage': label, 'command': command, 'exit_code': completed.returncode,
                                 'elapsed_seconds': round(time.monotonic()-start, 3), 'log': target.relative_to(ROOT).as_posix()})
        result['status'] = f'{label}_passed' if completed.returncode == 0 else f'{label}_failed'
        persist()
        print('END', run, label, completed.returncode, flush=True)
        return completed.returncode == 0
    app = win32.GetActiveObject('SldWorks.Application')
    before = documents(app)
    try:
        if phase in ['blades', 'all']:
            if not execute('native_blade', 'run_native_loft.py', '--build-loft', run, '--design', ROOT/case['input_file']):
                save_failed_trial(app, run)
                return result
            if case['kind'] == 'default_baseline':
                execute('baseline_comparison', 'compare_native_loft.py', run)
            # Four exact knot-insertion rounds tighten the bound without
            # changing geometry, so downstream transform guards have room.
            if not execute('envelope', 'screen_helical_envelope.py', run, '--min-refinements', 4):
                return result
            execute('blade_gate', 'verify_helical_candidate.py', run)
        if phase in ['downstream', 'all']:
            gate_path = ROOT/'output/native_loft_reconstruction'/run/'candidate_verification.json'
            if not gate_path.exists() or not json.loads(gate_path.read_text())['accepted_native_blade_and_radius']:
                result['downstream'] = 'not_attempted_source_blade_not_accepted'
                persist()
                return result
            if not execute('rotor', 'build_helical_rotor.py', run, run):
                save_failed_downstream(app, before, folder, 'rotor')
                return result
            if not execute('supports', 'build_helical_supports.py', run, run):
                save_failed_downstream(app, before, folder, 'supports')
                return result
            if not execute('coverage', 'check_support_coverage.py', run):
                return result
            result['status'] = 'all_geometric_gates_passed'
            if case['kind'] == 'default_baseline' and any(s['stage'] == 'baseline_comparison' and s['exit_code'] != 0 for s in result['stages']):
                result['status'] = 'supported_rotor_passed_baseline_reproduction_failed'
            persist()
        return result
    except Exception as exc:
        result['orchestration_error'] = {'type': type(exc).__name__, 'message': str(exc)}
        persist()
        print('ERROR', run, str(exc), flush=True)
        return result
    finally:
        cleanup(app, before, run, folder, phase)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase', choices=['blades', 'downstream', 'all'], default='all')
    parser.add_argument('--cases', nargs='*')
    args = parser.parse_args()
    manifest = json.loads((STUDY/'manifest.json').read_text())
    if args.cases and not set(args.cases) <= {c['run'] for c in manifest['cases']}:
        parser.error('Requested cases must be present in the frozen study manifest')
    for case in manifest['cases']:
        if not args.cases or case['run'] in args.cases:
            run_case(case, args.phase)
