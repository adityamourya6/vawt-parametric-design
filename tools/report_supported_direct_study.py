"""Compare completed supported direct-G1 models using saved native measurements."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from verify_helical_candidate import artifact_sha256

def read(path):return json.loads(path.read_text())

def main():
 out=ROOT/'output/supported_direct_study/summary1109';out.mkdir(parents=True,exist_ok=True)
 studies=[ROOT/'output/supported_direct_study'/name for name in ['g1pair1109','g1rest1109']]
 rows=[];preservation=[]
 for study in studies:
  check=read(study/'reference_preservation.json')
  if not check['unchanged'] or not check['cad_automation_restored']:raise ValueError('Reference preservation/state restoration failed')
  preservation.append(check)
  rows.extend(read(study/'results.json'))
 rows.sort(key=lambda r:-1 if r['case'].endswith('base') else int(r['case'][-2:]))
 expected={r['run'] for r in read(ROOT/'output/direct_surface_studies/directg1rest1109/all_eleven_cases.json')['cases'] if r['accepted']}
 if {r['run'] for r in rows}!=expected or len(rows)!=10:raise ValueError('Incomplete accepted-model evaluation')
 records=[]
 for row in rows:
  run=row['run'];base=ROOT/'output/helical_supports'/run
  record={'case':row['case'],'run':run,'blade_count':row['blade_count'],'status':row['status'],'all_geometric_gates_passed':False,'stage_results':row['stages']}
  if row['status']=='all_recorded_geometric_gates_passed':
   rotor=read(ROOT/'output/helical_rotors'/run/'validation.json');native=read(base/'validation.json');coverage=read(base/'coverage.json');measure=read(base/'assembly_measurements.json')
   if not rotor['accepted_blades_only_rotor'] or not native['accepted_native_contact_and_nonoverlap'] or not coverage['passed_sampled_interface_coverage']:raise ValueError('Inconsistent passing case')
   if coverage['source_validation_sha256']!=artifact_sha256(base/'validation.json') or measure['source_coverage_sha256']!=artifact_sha256(base/'coverage.json'):raise ValueError('Measurement binding mismatch')
   for report in [native,coverage,measure]:
    for name,sha in report['sha256'].items():
     if artifact_sha256(base/name)!=sha:raise ValueError('Artifact fingerprint mismatch')
   record.update(all_geometric_gates_passed=True,body_count=native['body_count'],body_pair_count=native['pair_count'],blade_pair_count=len(rotor['pairs']),interface_count=len(coverage['interfaces']),contact_sample_count=sum(r['contact_sample_count'] for r in coverage['interfaces']),max_sampled_contact_error_mm=max(r['max_contact_error_mm'] for r in coverage['interfaces']),minimum_blade_spacing_mm=measure['minimum_blade_spacing_mm'],conservative_radius_upper_mm=measure['conservative_radius_upper_mm'],conservative_radial_clearance_mm=measure['conservative_radial_clearance_mm'],dimensions_mm=measure['axis_dimensions_mm'],volume_mm3=measure['volume_mm3'],supported_native_filename=measure['native_filename'],artifact_sha256={name:artifact_sha256(base/name) for name in ['validation.json','coverage.json','assembly_measurements.json',measure['native_filename'],'rotor_supported.igs','coverage_samples.csv','coverage_meshes.npz']})
  records.append(record)
 passed=[r for r in records if r['all_geometric_gates_passed']]
 totals={key:sum(r[key] for r in passed) for key in ['body_count','body_pair_count','blade_pair_count','interface_count','contact_sample_count']}
 report={'model_count':len(records),'passed_count':len(passed),'cases':records,'totals':totals,'reference_preservation':preservation,'excluded_blade':'C07 remains rejected at the blade envelope gate; no complete rotor/support model generated.','scope':'Native multibody geometric checks at ten frozen accepted design inputs; finite coverage and rigid-copy sampling. Not full parameter-domain acceptance, structural bonding, manufacturing tolerances, CFD or physical performance.'}
 (out/'verification.json').write_text(json.dumps(report,indent=2))
 flat=[];lines=[]
 for r in records:
  name='Default' if r['case'].endswith('base') else r['case'].replace('doe1105','').upper()
  if r['all_geometric_gates_passed']:
   d=r['dimensions_mm'];flat.append({'case':name,'blades':r['blade_count'],'solids':r['body_count'],'width_X_mm':d['X'],'height_Y_mm':d['Y'],'depth_Z_mm':d['Z'],'blade_spacing_mm':r['minimum_blade_spacing_mm'],'radial_clearance_mm':r['conservative_radial_clearance_mm'],'volume_mm3':r['volume_mm3'],'native_file':r['supported_native_filename']})
   lines.append(f"| {name} | {r['blade_count']} | {r['body_count']} | {d['X']:.3f} x {d['Y']:.3f} x {d['Z']:.3f} | {r['minimum_blade_spacing_mm']:.3f} | {r['conservative_radial_clearance_mm']:.6f} | {r['volume_mm3']/1000:.3f} | [Part](../../helical_supports/{r['run']}/{r['supported_native_filename']}) |")
  else:lines.append(f"| {name} | {r['blade_count']} | - | - | - | - | - | {r['status']} |")
 with (out/'comparison.csv').open('w',newline='',encoding='utf-8') as f:
  writer=csv.DictWriter(f,fieldnames=list(flat[0]));writer.writeheader();writer.writerows(flat)
 fig,axes=plt.subplots(1,3,figsize=(13,5.5),sharey=True,layout='constrained')
 labels=[r['case'].replace('doe1105','')+f" ({r['blade_count']} blades)" for r in passed];y=np.arange(len(passed))
 for ax,key,title,scale in zip(axes,['minimum_blade_spacing_mm','conservative_radial_clearance_mm','volume_mm3'],['Minimum blade spacing (mm)','Conservative radial clearance (mm)','Total solid volume (cm3)'],[1,1,.001]):
  ax.barh(y,[r[key]*scale for r in passed],color='#287b99',height=.65);ax.set_title(title,fontsize=11);ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False);ax.set_yticks(y,labels)
 axes[0].invert_yaxis();fig.suptitle('Read-back measurements of the accepted supported models',fontsize=14)
 fig.savefig(out/'comparison.png',dpi=180,bbox_inches='tight');plt.close(fig)
 text=f'''# Direct-G1 complete supported-rotor evaluation

**{len(passed)} of {len(records)} accepted source designs complete every recorded native geometric gate.** Default and C03 were evaluated first, followed by the remaining eight accepted blades. Every model uses its frozen blade count and unchanged blade geometry, bounds and outer-radius limit.

Across the accepted supported models: **{totals['body_count']} native solids**, **{totals['body_pair_count']} body-pair nonoverlap checks**, **{totals['interface_count']} intended contact interfaces** and **{totals['contact_sample_count']} retained contact samples**. Blade-only rotors additionally pass {totals['blade_pair_count']} native spacing/intersection checks. Original native and inspection references remain byte-identical.

![Native dimensions, clearance and volume comparison](comparison.png)

| Design | Blades | Solids | X x Y x Z dimensions (mm) | Min. blade spacing (mm) | Radial clearance (mm) | Volume (cm3) | Supported model |
|---|---:|---:|---|---:|---:|---:|---|
'''+ '\n'.join(lines)+'''

## What is verified

1. Each direct-G1 source blade is authorized through its native, finished-body, smooth-join, independent-surface and radius checks, with saved fingerprints. C07 cannot pass this source gate.
2. Native body copies are equally spaced around global Y according to the design's N=2/3/4 count. Surface samples verify the rigid transforms; native blade pairs have positive clearance and no solid intersections.
3. The preserved shaft/hub body is copied. Elliptical arms are regenerated at the recorded lower and upper stations, then trimmed against the hub and intended blade. Exactly one target blade and one hub-connected arm component are required.
4. Every arm has zero native contact gap within the recorded criterion, no positive-volume penetration into hub/blade, and forms a single zero-fault temporary union with each intended mating body.
5. Every final model rebuilds with the expected 1+3N solids and zero reported native faults. All body pairs are checked for unintended overlap. The conservative complete-model radial enclosure is inside the unchanged 137.9674914715258 mm limit.
6. Two native mesh refinement levels assess each arm-end projected coverage against the full ellipse. Each interface retains 101 native contact samples. Coverage and mesh-convergence thresholds remain unchanged.
7. The saved models are reopened under unique names; native solid counts, fault status, full-axis extrema and total solid volumes are measured and saved with fingerprints.

The **560 mm overall height** includes the preserved shaft extending to Y=-150 mm below the 410 mm blade span. Dimensions come from native extreme-point queries, not a padded display bounding box. Volumes sum the nonoverlapping native solids; no material density or mass is assumed.

## C07 remains excluded

C07 is a valid and accurately generated blade but exceeds the fixed envelope. Its saved blade remains in the [eleven-design blade study](../../direct_surface_studies/directg1rest1109/VERIFICATION.md). No complete supported model is created from a rejected source blade.

## Evidence and reproduction

- [Full geometric verification and artifact fingerprints](verification.json)
- [Comparison CSV](comparison.csv)
- [Initial default/C03 stage results](../g1pair1109/results.json)
- [Remaining eight stage results](../g1rest1109/results.json)
- Each linked native part has an adjacent `validation.json`, `coverage.json`, `coverage_samples.csv`, `coverage_meshes.npz`, `assembly_measurements.json` and IGES export.

Generation is serial. The source blade run names identify the rotor and supported-model folders. Use fresh output names for a new independent study, or preserve the existing generated geometry before attempting to rerun; builders intentionally refuse existing output directories.

For an independent default regeneration without overwriting archived output folders, choose a fresh run name:

```powershell
python tools/build_helical_rotor.py g1repeat1109base freshdefault
python tools/build_helical_supports.py freshdefault freshdefault
python tools/check_support_coverage.py freshdefault
python tools/measure_supported_rotors.py --runs freshdefault
```

The deliverables are **SolidWorks multibody parts**, regenerated through Python, rather than mated SLDASM assemblies or editable native loft feature trees. Support joints are regenerated to the new blade surfaces and are not claimed to reproduce the historical penetrating joints. Geometric contact and sampled coverage do not establish structural bonding, strength, manufacturing fit, CFD quality or physical performance. These ten finite cases do not certify the entire continuous parameter domain.
'''
 (out/'VERIFICATION.md').write_text(text,encoding='utf-8')
 print('SUPPORTED_SUMMARY',len(passed),len(records),totals)
if __name__=='__main__':main()
