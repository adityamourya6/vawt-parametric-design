import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_state_evolution import weighted_change,INITIAL,FINAL,load_state
from aero.su2_backend import binary_hash

ROOT=Path('output/e387_state_evolution/20261116/updates301_401')


class StateEvolutionTests(unittest.TestCase):
    def test_scalar_vector_changes_and_zero_baseline(self):
        a=np.array([1.,2.]);b=np.array([2.,4.]);w=np.array([1.,3.])
        result=weighted_change(a,b,w)
        self.assertEqual(result['relative_l2_change'],1.)
        self.assertAlmostEqual(result['absolute_rms_change'],np.sqrt(13/4))
        self.assertEqual(result['initial_mean'],1.75)
        vector=weighted_change(np.column_stack([a,a]),np.column_stack([b,b]),w)
        self.assertEqual(vector['relative_l2_change'],1.)
        self.assertAlmostEqual(vector['absolute_rms_change'],np.sqrt(13/2))
        self.assertIsNone(weighted_change(np.zeros(2),np.ones(2),w)['relative_l2_change'])
        with self.assertRaises(ValueError):weighted_change(a,b,[0,1])
        with self.assertRaises(ValueError):weighted_change(a,[np.nan,1],w)

    def test_saved_lineage_and_archive_identity(self):
        saved=json.loads((ROOT/'analysis.json').read_text())
        self.assertEqual(binary_hash(INITIAL/'restart_flow.dat'),saved['initial_restart']['sha256'])
        self.assertEqual(binary_hash(FINAL/'restart_flow.dat'),saved['final_restart']['sha256'])
        a,fields,metadata=load_state(INITIAL/'restart_flow.dat',175775)
        b,other,_=load_state(FINAL/'restart_flow.dat',175775)
        np.testing.assert_array_equal(a,b)
        self.assertEqual(saved['continuation_updates'],100)
        self.assertTrue(saved['coordinate_order_identical'])
        self.assertTrue(saved['source_states_preserved'])
        self.assertEqual(sum(saved['region_counts'].values()),175775)
        self.assertAlmostEqual(sum(saved['region_area_fractions'].values()),1.,places=12)
        self.assertEqual(binary_hash(INITIAL/'surface_flow.vtk'),saved['source_surface_sha256']['initial'])
        self.assertEqual(binary_hash(FINAL/'surface_flow.vtk'),saved['source_surface_sha256']['final'])
        self.assertFalse(saved['aerodynamic_validated']);self.assertFalse(saved['actual_design_eligible'])
