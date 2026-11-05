"""Close generated idle CAD trials, preserving unknown or modified saved work."""
import argparse
import json
from pathlib import Path

import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]


def get0(obj, name):
    value = getattr(obj, name)
    return value() if callable(value) and not hasattr(value, '_oleobj_') else value


def documents(app):
    result = []
    doc = get0(app, 'GetFirstDocument')
    while doc:
        result.append({'title': get0(doc, 'GetTitle'), 'path': get0(doc, 'GetPathName'), 'dirty': bool(get0(doc, 'GetSaveFlag'))})
        doc = get0(doc, 'GetNext')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keep-run', required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not args.keep_run.isalnum() or args.report.exists():
        raise ValueError('Use an alphanumeric run and a new report path')
    native_root = (ROOT/'output/native_loft_reconstruction').resolve()
    keep = (native_root/args.keep_run/'reconstructed_blade.SLDPRT').resolve()
    reference = (ROOT/'output/verified_assembly/vawt_verified.SLDPRT').resolve()
    known_unsaved = set()
    for log in native_root.glob('*/build.log'):
        for line in log.read_text().splitlines():
            if line.startswith('NEW_PART|'):
                known_unsaved.add(line.split('|', 1)[1])
    app = win32.GetActiveObject('SldWorks.Application')
    before = documents(app)
    if not any(row['path'] and Path(row['path']).resolve() == keep for row in before):
        raise RuntimeError('The requested working model is not open')
    closed, preserved = [], []
    for row in before:
        path = Path(row['path']).resolve() if row['path'] else None
        generated_saved = path is not None and path.is_relative_to(native_root)
        generated_unsaved = path is None and row['title'] in known_unsaved
        eligible = (generated_saved or path == reference) and not row['dirty']
        eligible = eligible or generated_unsaved
        if path == keep or not eligible:
            preserved.append(row)
            continue
        if args.apply:
            # Full paths distinguish the several identical reconstructed_blade titles.
            app.CloseDoc(row['path'] or row['title'])
        closed.append(row)
    after = documents(app)
    if args.apply:
        remaining = {(row['title'], row['path']) for row in after}
        if any((row['title'], row['path']) in remaining for row in closed):
            raise RuntimeError('At least one requested document did not close')
        if not any(row['path'] and Path(row['path']).resolve() == keep for row in after):
            raise RuntimeError('Working model is no longer open')
        errors = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        app.ActivateDoc3(str(keep), False, 0, errors)
        if Path(get0(app.ActiveDoc, 'GetPathName')).resolve() != keep:
            raise RuntimeError('Working model was not activated')
    report = {'applied': args.apply, 'before': before, 'closed' if args.apply else 'would_close': closed,
        'preserved': preserved, 'after': after,
        'scope': 'Closed generated idle trials and the clean reference without saving; unsaved generated diagnostic parts were discarded. Unknown or modified saved documents are preserved.'}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2))
    print(json.dumps({'applied': args.apply, 'before_count': len(before), 'closed_count': len(closed), 'remaining_count': len(after)}, indent=2))


if __name__ == '__main__':
    main()
