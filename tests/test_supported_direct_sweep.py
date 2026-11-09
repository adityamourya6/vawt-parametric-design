import csv
import json
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from verify_helical_candidate import artifact_sha256
from check_support_coverage import mesh_metrics,coverage_decision

def read(p):return json.loads(p.read_text())

class SupportedDirectSweepTests(unittest.TestCase):
 def test_complete_ten_model_summary_and_preserved_references(self):
  summary=read(ROOT/'output/supported_direct_study/summary1109/verification.json')
  self.assertEqual(summary['model_count'],10);self.assertEqual(summary['passed_count'],10)
  self.assertEqual(summary['totals'],{'body_count':103,'body_pair_count':501,'blade_pair_count':35,'interface_count':124,'contact_sample_count':12524})
  self.assertNotIn('doe1105c07',{r['case'] for r in summary['cases']})
  for record in summary['reference_preservation']:
   self.assertTrue(record['unchanged']);self.assertEqual(record['before'],record['after'])
  for row in summary['cases']:
   self.assertTrue(row['all_geometric_gates_passed'])
   out=ROOT/'output/helical_supports'/row['run']
   for name,sha in row['artifact_sha256'].items():self.assertEqual(artifact_sha256(out/name),sha)
   self.assertGreater(row['conservative_radial_clearance_mm'],0)
   self.assertGreater(row['minimum_blade_spacing_mm'],0)
   self.assertEqual(row['body_count'],1+3*row['blade_count'])
   self.assertAlmostEqual(row['dimensions_mm']['Y'],560.)

 def test_remaining_eight_native_and_source_gate_bindings(self):
  rows=read(ROOT/'output/supported_direct_study/g1rest1109/results.json')
  self.assertEqual(len(rows),8)
  for row in rows:
   run=row['run'];n=row['blade_count'];source=ROOT/'output/native_loft_reconstruction'/run;rotor_path=ROOT/'output/helical_rotors'/run/'validation.json';rotor=read(rotor_path);out=ROOT/'output/helical_supports'/run;native=read(out/'validation.json')
   self.assertEqual(row['status'],'all_recorded_geometric_gates_passed')
   self.assertEqual(rotor['source_gate_filename'],'direct_rotor_source.json')
   self.assertEqual(rotor['source_gate_sha256'],artifact_sha256(source/'direct_rotor_source.json'))
   self.assertEqual(native['source_gate_sha256'],artifact_sha256(rotor_path))
   self.assertTrue(rotor['accepted_blades_only_rotor']);self.assertEqual(rotor['body_count'],n)
   self.assertTrue(all(p['passed'] for p in rotor['pairs']))
   self.assertTrue(native['accepted_native_contact_and_nonoverlap']);self.assertEqual(native['body_count'],1+3*n)
   self.assertFalse(any(native['fault_counts']));self.assertEqual(native['positive_intersections'],[])
   self.assertEqual(native['pair_count'],(1+3*n)*3*n//2)
   self.assertEqual(len(native['arms']),2*n)

 def test_remaining_eight_contact_coverage_replays(self):
  for row in read(ROOT/'output/supported_direct_study/g1rest1109/results.json'):
   out=ROOT/'output/helical_supports'/row['run'];native=read(out/'validation.json');coverage=read(out/'coverage.json')
   self.assertTrue(coverage['passed_sampled_interface_coverage']);self.assertEqual(len(coverage['interfaces']),4*row['blade_count'])
   self.assertEqual(coverage['source_validation_sha256'],artifact_sha256(out/'validation.json'))
   with (out/'coverage_samples.csv').open(newline='') as f:samples=list(csv.DictReader(f))
   with np.load(out/'coverage_meshes.npz',allow_pickle=False) as meshes:
    for face in coverage['interfaces']:
     index=face['arm_index'];kind=face['interface'];angle=np.radians(native['arms'][index]['heading_deg']);direction=[np.cos(angle),0.,np.sin(angle)]
     areas=[mesh_metrics(meshes[f'arm{index}_{kind}_level{level}'],direction)['projected_area_mm2'] for level in [0,1]]
     errors=[float(p['target_gap_mm']) for p in samples if int(p['arm_index'])==index and p['interface']==kind]
     self.assertEqual(len(errors),101)
     self.assertTrue(coverage_decision(areas,face['expected_ellipse_projected_area_mm2'],errors)[2])
if __name__=='__main__':unittest.main()
