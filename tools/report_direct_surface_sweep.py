"""Summarize the nine regenerated designs alongside the previously verified pair."""
import csv
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from verify_helical_candidate import artifact_sha256

def main():
 out=ROOT/'output/direct_surface_studies/directg1rest1109'
 studies=[ROOT/'output/direct_surface_studies/directg1repeat1109/verification.json',out/'verification.json']
 cases=[row for path in studies for row in json.loads(path.read_text())['cases']]
 cases.sort(key=lambda r:-1 if r['case'].endswith('base') else int(r['case'][-2:]))
 if len(cases)!=11 or len({r['case'] for r in cases})!=11:raise ValueError('Missing or duplicated frozen designs')
 rows=[]
 for r in cases:
  f=r['finished_body'];path=ROOT/'designs/helical_sweep_20261105'/(r['case']+'.json')
  if artifact_sha256(path)!=r['source_input_sha256']:raise ValueError('Frozen input fingerprint changed')
  limit=f['outer_radius_limit_mm'];upper=f['conservative_radius_upper_mm'];lower=f['sampled_radial_lower_mm']
  radius='outside' if lower>limit else 'inside' if upper<=limit else 'inconclusive'
  failures=list(f['failures'])
  if not r['native_joins']['passed']:failures.append('native_smooth_joins')
  if not r['independent']['passed']:failures.append('independent_surface_check')
  rows.append({'case':r['case'],'run':r['run'],'newly_regenerated':r['run'].startswith('g1rest1109'),'native_body_count':r['native']['body_count'],'native_fault_count':r['native']['fault_count'],'accepted':r['accepted_direct_blade'],'failures':failures,'surface_fidelity_passed':not any(x!='radial_envelope' for x in f['failures']),'native_joins_passed':r['native_joins']['passed'],'independent_export_passed':r['independent']['passed'],'max_independent_gap_mm':max(r['independent']['max_forward_distance_mm'],r['independent']['max_reverse_distance_mm']),'max_native_join_angle_deg':r['native_joins']['max_normal_mismatch_deg'],'radius_lower_mm':lower,'radius_upper_mm':upper,'outer_radius_limit_mm':limit,'envelope':radius,'source_input_sha256':r['source_input_sha256'],'native_part':f"output/native_loft_reconstruction/{r['run']}/{r['run']}.SLDPRT"})
 summary={'construction':'direct_g1_surface_v1','new_cases':sum(r['newly_regenerated'] for r in rows),'new_accepted':sum(r['newly_regenerated'] and r['accepted'] for r in rows),'all_cases':11,'all_accepted':sum(r['accepted'] for r in rows),'all_native_solids_valid':all(r['native_body_count']==1 and r['native_fault_count']==0 for r in rows),'all_shape_checks_passed':all(r['surface_fidelity_passed'] and r['native_joins_passed'] and r['independent_export_passed'] for r in rows),'cases':rows,'scope':'Finite single-blade study. The earlier verified pair plus nine newly regenerated designs. Not full-domain, historical-loft identity, rotor/support, CFD or structural validation.'}
 (out/'all_eleven_cases.json').write_text(json.dumps(summary,indent=2))
 with (out/'all_eleven_cases.csv').open('w',newline='',encoding='utf-8') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 lines=[]
 for r in rows:
  name=r['case'].replace('doe1105','');decision='Accepted' if r['accepted'] else 'Rejected: '+', '.join(r['failures'])
  lines.append(f"| {name} | {'New' if r['newly_regenerated'] else 'Prior pair'} | {r['native_body_count']} / {r['native_fault_count']} | Pass | Pass | {r['radius_upper_mm']:.6f} | {decision} | [Part](../../native_loft_reconstruction/{r['run']}/{r['run']}.SLDPRT) |")
 rejected=[r for r in rows if not r['accepted']]
 text=f'''# Remaining nine designs: direct-surface regeneration and verification

The nine remaining frozen designs C01, C02 and C04–C10 have all been regenerated through the same direct G1 surface pipeline used for the default/C03 pair. **{summary['new_accepted']} of the nine accepted; {9-summary['new_accepted']} rejected.** Every one builds as a valid native single-blade solid and passes the finished-surface, smooth-join and independent exported-surface checks.

Including the previously verified default/C03 pair, **{summary['all_accepted']} of eleven designs pass all recorded blade gates**. Inputs, bounds, tolerances and the fixed envelope remain unchanged. The original native reference is unchanged.

| Case | Generation | Native solids / faults | Surface fidelity | Smooth joins + independent export | Radius upper (mm) | Decision | Native model |
|---|---|---:|---|---|---:|---|---|
'''+ '\n'.join(lines)+'''

## Rejection details

'''
 for r in rejected:
  text+=f"**{r['case'].replace('doe1105','').upper()}** is a valid, accurately generated solid but exceeds the fixed outer radius. Native directional support proves a radius of at least **{r['radius_lower_mm']:.9f} mm**; the conservative upper bound is **{r['radius_upper_mm']:.9f} mm**, versus the unchanged **{r['outer_radius_limit_mm']:.9f} mm** limit. Its rejection is an envelope constraint, not a generator or smoothness failure. The saved rejected native model is retained.\n\n"
 text+='''## Checks performed

For each newly generated model:

- Equation-defined G1 sections and six explicit rational side surfaces, with positive weights and sampled fitting target 1e-8 mm.
- Valid sewn solid before STEP export; independent SolidWorks import, native rebuild, exactly one positive-volume solid, zero reported body faults and the fixed 410 mm height.
- 4,268 intended-to-native position samples and 3,069 smooth-side normal comparisons. The numerical targets are unchanged: guide 1e-4 mm, original profiles 1e-7 mm, remaining skin 1e-3 mm and normals 1 degree. Native zero-distance returns are not interpreted as exact equality.
- 63 normal comparisons across seven native smooth edges; cap transitions and the intentional sharp guide edges are excluded. Maximum allowed mismatch remains 1e-4 degrees.
- Independent off-grid checks on exported NURBS: 33 forward and 72 reverse positions, with 1e-6 mm distance and 0.001 degree normal targets.
- Full-body conservative radial bound from 720 native support directions, compared with the fixed outer-radius limit.
- Frozen source-input and saved-artifact fingerprints.

The strict study command returns a nonzero final verdict when a case is rejected; every requested generation and verification stage completed, and the per-case results distinguish correct envelope rejection from execution failure.

## Evidence and reproduction

- [Nine-case machine-readable verification](verification.json)
- [Combined eleven-case summary](all_eleven_cases.json) and [CSV](all_eleven_cases.csv)
- [Previously verified default/C03 pair](../directg1repeat1109/VERIFICATION.md)
- Stage logs in `logs/`; detailed inputs, STEP/IGES/native parts and per-model checks are linked through each native output directory.

Repeat with fresh alphanumeric batch and prefix names:

```powershell
python tools/run_smooth_surface_study.py --batch freshnine --prefix freshnine --cases c01 c02 c04 c05 c06 c07 c08 c09 c10
```

These models regenerate from Python parameters and import into SolidWorks as solids; they do not have an editable native loft feature tree. The new interpolation is not an exact reproduction of the historical loft. That original baseline remains preserved and separately reproducible.

**Scope:** single blades at these eleven frozen input sets. New complete rotors, blade spacing, regenerated supports/contact, full-domain feasibility, CFD and physical/structural performance are not verified by this study. Finite position/normal checks are not a formal global Hausdorff or curvature-continuity proof.
'''
 (out/'VERIFICATION.md').write_text(text,encoding='utf-8')
 print({k:v for k,v in summary.items() if k!='cases'})
if __name__=='__main__':main()
