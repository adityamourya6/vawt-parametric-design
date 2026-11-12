import copy
import json
from pathlib import Path
import tempfile
import unittest
from aero.evaluator import FIXTURE, OperatingPoint, evaluate_fixture, preflight
from aero.match_qblade_cells import REFERENCE
from aero.polars import PolarRequest, cache_key

POLAR=REFERENCE/'vendor_export/Polars/NACA_0021_MultiRePolar.plr'


class EvaluatorTests(unittest.TestCase):
    def test_section_identity_and_sampled_coverage_are_enforced(self):
        geometry=json.loads(Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json').read_text())
        shape=geometry['stations'][0]['shape']['shape_id']
        request=PolarRequest(shape,100000.,alpha_deg=(-1.,0.,1.))
        backend={'name':'manufactured_test_only'}
        document={'schema_version':1,'request':request.as_dict(),'backend':backend,
            'cache_key':cache_key(request,backend),'aerodynamic_validated':True,
            'samples':[{'alpha_deg':a,'status':'converged','cl':0.,'cd':.01,'cm':0.} for a in request.alpha_deg]}
        result=preflight(geometry,OperatingPoint(3.1,2),{shape:[document]},motion_sign=1)
        self.assertEqual(result['sampled_polar_queries'],72)
        self.assertGreater(result['failed_sampled_polar_queries'],0)
        self.assertIn('sampled_uninduced_polar_coverage_gap',result['blockers'])
        self.assertIsNone(result['metrics'])
        other=copy.deepcopy(document);other['request']['shape_id']='wrong-shape'
        with self.assertRaises(ValueError):preflight(geometry,OperatingPoint(3.1,2),{shape:[other]},1)

    def test_fixture_metrics_and_eligibility_are_separate(self):
        result=evaluate_fixture(dict(FIXTURE),OperatingPoint(3.1,2),POLAR,1,72)
        metrics=result['metrics']
        self.assertAlmostEqual(metrics['cp'],.389091388831131)
        self.assertAlmostEqual(metrics['power_W'],metrics['torque_Nm']*metrics['omega_rad_s'])
        self.assertAlmostEqual(metrics['cp'],2*metrics['cq'])
        self.assertTrue(result['numerical_completion'])
        self.assertEqual(result['constrained_cells'],9)
        self.assertFalse(result['actual_design_eligible'])
        self.assertFalse(result['aerodynamic_validated'])

    def test_changed_inputs_cannot_silently_use_hardcoded_backend(self):
        changed=copy.deepcopy(FIXTURE);changed['radius_m']*=2
        cases=[(changed,OperatingPoint(3.1,2),POLAR,1),
            (FIXTURE,OperatingPoint(4,2),POLAR,1),
            (FIXTURE,OperatingPoint(3.1,2),POLAR,-1),
            (FIXTURE,OperatingPoint(3.1,4),POLAR,1),
            (FIXTURE,OperatingPoint(float('nan'),2),POLAR,1)]
        for args in cases:
            with self.assertRaises(ValueError):evaluate_fixture(*args)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'polar';path.write_text(POLAR.read_text()+'\nchanged')
            with self.assertRaises(ValueError):evaluate_fixture(FIXTURE,OperatingPoint(3.1,2),path,1)

    def test_actual_baseline_has_actionable_blockers_and_no_power(self):
        geometry=json.loads(Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json').read_text())
        result=preflight(geometry,OperatingPoint(3.1,2))
        self.assertIn('rotation_convention_unconfirmed',result['blockers'])
        self.assertIn('missing_section_polars',result['blockers'])
        self.assertIn('actual_geometry_dms_adapter_not_qualified',result['blockers'])
        self.assertIsNone(result['metrics'])
        signed=preflight(geometry,OperatingPoint(3.1,2),motion_sign=-1)
        self.assertNotIn('rotation_convention_unconfirmed',signed['blockers'])
        self.assertIsNotNone(signed['sampled_uninduced_coverage'])
        self.assertFalse(signed['actual_design_eligible'])
        for field,value in [('units','mm'),('rotation_axis',[0,1,0])]:
            broken=copy.deepcopy(geometry);broken[field]=value
            with self.assertRaises(ValueError):preflight(broken,OperatingPoint(3.1,2))
