"""CAD for every finalist in output/rotor_validation/finalists/finalists.json: blade, rotor (all blades) and full
assembly (blades + support arms + central shaft/hubs + base), with the same builder and checks as
tools/build_full_cad.py. Writes output/cad_exports/20261125/<name>/<name>_{blade,rotor,full}.step and full_model.json.
Usage: python tools/build_finalist_cad.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import build_full_cad as bfc                                        # noqa: E402

bfc.OUT = ROOT/'output/cad_exports/20261125'


def main():
    fin = json.loads((ROOT/'output/rotor_validation/finalists/finalists.json').read_text())['finalists']
    central, base = bfc.reference_parts()
    summary = {}
    for f in fin:
        rep = bfc.build(f['name'], f['params'], central, base)
        summary[f['name']] = {'id': f['id'], 'solids_in_full_model': rep['solids_in_full_model'],
                              'arms': {c['station']: {k: round(c[k], 6) for k in ('volume_mm3', 'gap_blade_mm', 'gap_hub_mm',
                                                                                 'overlap_blade_mm3', 'overlap_hub_mm3')}
                                       for c in rep['arm_checks_blade0']}}
        print(f['name'], json.dumps(summary[f['name']]['arms']), flush=True)
    (bfc.OUT/'finalists_cad_summary.json').write_text(json.dumps(summary, indent=1)+'\n')


if __name__ == '__main__':
    main()
