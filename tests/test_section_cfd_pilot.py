import json
from pathlib import Path
import unittest
import numpy as np
from aero.section_cfd_pilot import load_motion_policy
from aero.evaluator import _hash

ROOT=Path('output/section_cfd_pilot/20261111')


class PilotTests(unittest.TestCase):
    def test_approved_rotation_and_pilot_similarity(self):
        policy=load_motion_policy();self.assertEqual(policy['angular_axis'],[0,1,0])
        coverage=json.loads((ROOT/'baseline_coverage.json').read_text())
        self.assertEqual(coverage['motion_sign_relative_to_positive_CAD_phase'],-1)
        self.assertTrue(all(r['omega_rad_s']<0 for r in coverage['records']))
        spec=json.loads((ROOT/'pilot.json').read_text())
        for case in spec['cases']:
            u=np.array(case['velocity']);lift=np.array(case['force_projection']['lift'])
            self.assertAlmostEqual(np.linalg.norm(u)*case['chord']*case['density']/case['dynamic_viscosity'],case['reynolds'])
            self.assertAlmostEqual(u@lift,0)
            self.assertAlmostEqual(np.degrees(np.arctan2(u[1],u[0])),case['angle_deg'])
            self.assertIsNone(case['cl'])
        self.assertFalse(spec['aerodynamic_validated'])

    def test_archived_mesh_orientation_and_boundary_evidence(self):
        report=json.loads((ROOT/'mesh_report.json').read_text())
        self.assertEqual(report['status'],'mesh_generated_geometry_screen_passed')
        self.assertEqual(_hash(ROOT/'section.msh'),report['mesh_sha256_lf'])
        self.assertGreater(report['minimum_scaled_jacobian'],0)
        self.assertFalse(report['cfd_mesh_accepted'])
        lines=(ROOT/'section.msh').read_text().splitlines()
        start=lines.index('$Nodes');n=int(lines[start+1]);nodes={}
        for line in lines[start+2:start+2+n]:
            fields=line.split();nodes[int(fields[0])]=np.array(list(map(float,fields[1:3])))
        start=lines.index('$Elements');n=int(lines[start+1]);areas=[]
        for line in lines[start+2:start+2+n]:
            fields=list(map(int,line.split()));kind=fields[1]
            if kind not in [2,3]:continue
            indices=fields[3+fields[2]:];p=np.array([nodes[i] for i in indices]);q=np.roll(p,-1,axis=0)
            areas.append(.5*sum(p[:,0]*q[:,1]-p[:,1]*q[:,0]))
        self.assertEqual(len(areas),report['surface_elements'])
        self.assertGreater(min(areas),0)
        self.assertAlmostEqual(sum(areas),np.pi*20**2,delta=2.)
