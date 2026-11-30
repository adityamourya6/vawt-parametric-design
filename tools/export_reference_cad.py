"""Export the preserved native reference rotor, base and their assembly placement to STEP (read-only).

Opens output/verified_assembly/{vawt_verified.SLDPRT, vawt base_verified.SLDPRT, Assem vawt_verified.SLDASM}
read-only in the running SolidWorks session, saves STEP copies and the component transforms to
output/cad_exports/reference/, and checks the native files' SHA-256 before and after (they must not change).
Usage: python tools/export_reference_cad.py
"""
import hashlib
import json
from pathlib import Path

import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'output/verified_assembly'
OUT = ROOT/'output/cad_exports/reference'
FILES = {'rotor': 'vawt_verified.SLDPRT', 'base': 'vawt base_verified.SLDPRT', 'assembly': 'Assem vawt_verified.SLDASM'}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    before = {k: sha(SRC/v) for k, v in FILES.items()}
    app = win32.Dispatch('SldWorks.Application')
    e = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    w = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    null = win32.VARIANT(pythoncom.VT_DISPATCH, None)
    rep = {'scope': 'Read-only STEP export of the preserved native reference; geometry not modified', 'parts': {}}
    opened = []
    try:
        for key, typ in (('rotor', 1), ('base', 1), ('assembly', 2)):
            doc = app.OpenDoc6(str(SRC/FILES[key]), typ, 1 | 2, '', e, w)     # read-only | silent
            if doc is None:
                raise RuntimeError(f'open failed {key}: {e.value}')
            opened.append(doc.GetTitle)
            if key == 'assembly':
                comps = []
                for c in doc.GetComponents(True) or []:
                    t = c.Transform2
                    comps.append({'name': c.Name2, 'path': c.GetPathName, 'transform_arraydata': list(t.ArrayData) if t else None})
                rep['assembly_components'] = comps
                continue
            target = OUT/f'{key}_reference.step'
            if not doc.Extension.SaveAs(str(target), 0, 1 | 2, null, e, w) or e.value:  # silent | copy
                raise RuntimeError(f'STEP save failed {key}: {e.value}')
            bodies = doc.GetBodies2(0, False) or []
            rep['parts'][key] = {'source': FILES[key], 'step': target.name, 'solid_bodies': len(bodies)}
    finally:
        for title in opened:
            app.CloseDoc(title)
    after = {k: sha(SRC/v) for k, v in FILES.items()}
    rep['native_sha256_before'], rep['native_sha256_after'] = before, after
    rep['native_unchanged'] = before == after
    (OUT/'reference_export.json').write_text(json.dumps(rep, indent=1)+'\n')
    print(json.dumps(rep, indent=1))
    if before != after:
        raise RuntimeError('native reference changed')


if __name__ == '__main__':
    main()
