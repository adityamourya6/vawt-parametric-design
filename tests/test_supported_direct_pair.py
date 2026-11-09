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

class SupportedDirectPairTests(unittest.TestCase):
 def test_pair_complete_native_rotors_and_supported_models(self):
  study=ROOT/'output/supported_direct_study/g1pair1109'
  rows=json.loads((study/'results.json').read_text())
  self.assertEqual({r['case'] for r in rows},{'doe1105base','doe1105c03'})
  preservation=json.loads((study/'reference_preservation.json').read_text())
  self.assertTrue(preservation['unchanged']);self.assertTrue(preservation['cad_automation_restored'])
  for row in rows:
   self.assertEqual(row['status'],'all_recorded_geometric_gates_passed')
   self.assertTrue(all(s['exit_code']==0 for s in row['stages']))
   run=row['run'];n=row['blade_count'];rotor=json.loads((ROOT/'output/helical_rotors'/run/'validation.json').read_text());out=ROOT/'output/helical_supports'/run;native=json.loads((out/'validation.json').read_text());measurement=json.loads((out/'assembly_measurements.json').read_text())
   self.assertTrue(rotor['accepted_blades_only_rotor']);self.assertEqual(rotor['body_count'],n)
   self.assertTrue(all(p['passed'] and p['minimum_distance_mm']>0 for p in rotor['pairs']))
   self.assertTrue(native['accepted_native_contact_and_nonoverlap']);self.assertEqual(native['body_count'],1+3*n)
   self.assertEqual(native['positive_intersections'],[]);self.assertFalse(any(native['fault_counts']))
   self.assertEqual(native['pair_count'],native['body_count']*(native['body_count']-1)//2)
   self.assertGreater(measurement['volume_mm3'],0);self.assertAlmostEqual(measurement['axis_dimensions_mm']['Y'],560.)
   for name,digest in measurement['sha256'].items():self.assertEqual(artifact_sha256(out/name),digest)

 def test_pair_coverage_replays_saved_meshes_and_contact_samples(self):
  for run in ['g1repeat1109base','g1repeat1109c03']:
   out=ROOT/'output/helical_supports'/run;native=json.loads((out/'validation.json').read_text());coverage=json.loads((out/'coverage.json').read_text())
   self.assertTrue(coverage['passed_sampled_interface_coverage'])
   self.assertEqual(artifact_sha256(out/'validation.json'),coverage['source_validation_sha256'])
   for name,digest in coverage['sha256'].items():self.assertEqual(artifact_sha256(out/name),digest)
   with (out/'coverage_samples.csv').open(newline='') as f:samples=list(csv.DictReader(f))
   with np.load(out/'coverage_meshes.npz',allow_pickle=False) as meshes:
    for interface in coverage['interfaces']:
     index=interface['arm_index'];kind=interface['interface'];angle=np.radians(native['arms'][index]['heading_deg']);direction=[np.cos(angle),0.,np.sin(angle)]
     areas=[mesh_metrics(meshes[f'arm{index}_{kind}_level{level}'],direction)['projected_area_mm2'] for level in [0,1]]
     errors=[float(p['target_gap_mm']) for p in samples if int(p['arm_index'])==index and p['interface']==kind]
     self.assertEqual(len(errors),101)
     self.assertTrue(coverage_decision(areas,interface['expected_ellipse_projected_area_mm2'],errors)[2])
if __name__=='__main__':unittest.main()
