import json
from pathlib import Path
import tempfile
import unittest
from aero.e387_acoustic_cfl_long import SOURCE,configuration,paired_guard
from aero.su2_continuation_report import options


class AcousticLongConfigurationTests(unittest.TestCase):
    def test_physics_and_linear_targets_preserved_with_common_checkpoint_policy(self):
        before=options(SOURCE/'case.cfg');pair=[]
        with tempfile.TemporaryDirectory() as directory:
            for cfl in [2.,20.]:
                p=Path(directory)/'case.cfg';p.write_text(configuration((SOURCE/'case.cfg').read_text(),cfl));after=options(p);pair.append(after)
                expected={'ITER','OUTPUT_FILES','OUTPUT_WRT_FREQ'}|({'CFL_NUMBER'} if cfl==20 else set())
                self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},expected)
                self.assertEqual(after['ITER'],'301');self.assertEqual(after['OUTPUT_WRT_FREQ'],'50')
                for key in ['LINEAR_SOLVER_ITER','LINEAR_SOLVER_ERROR','LOW_MACH_PREC','CFL_REDUCTION_TURB','MAX_UPDATE_FLOW']:
                    self.assertEqual(after[key],before[key])
            self.assertEqual({k for k in pair[0].keys()|pair[1].keys() if pair[0].get(k)!=pair[1].get(k)},{'CFL_NUMBER'})

    def test_unregistered_cfl_and_ambiguous_frequency_rejected(self):
        text=(SOURCE/'case.cfg').read_text()
        with self.assertRaises(ValueError):configuration(text,200.)
        with self.assertRaises(ValueError):configuration(text+'\nOUTPUT_WRT_FREQ= 100\n',20.)

    def test_peer_failure_stops_pair_but_partial_metadata_does_not(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);own=root/'cfl2';peer=root/'cfl20';own.mkdir();peer.mkdir()
            self.assertIsNone(paired_guard(own))
            (peer/'run.json').write_text('{')
            self.assertIsNone(paired_guard(own))
            (peer/'run.json').write_text(json.dumps({'status':'batch_completed'}))
            self.assertIsNone(paired_guard(own))
            (peer/'run.json').write_text(json.dumps({'status':'failed'}))
            self.assertIn('registered paired stop',paired_guard(own))
