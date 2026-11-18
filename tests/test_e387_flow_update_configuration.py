import tempfile
from pathlib import Path
import unittest
from aero.e387_flow_update_probe import configuration,SOURCE
from aero.su2_continuation_report import options


class FlowUpdateConfigurationTests(unittest.TestCase):
    def test_only_registered_limits_budget_and_io_change(self):
        before=options(SOURCE/'case.cfg');configs=[]
        with tempfile.TemporaryDirectory() as directory:
            for limit in [.2,1.]:
                p=Path(directory)/'case.cfg';p.write_text(configuration((SOURCE/'case.cfg').read_text(),limit));after=options(p);configs.append(after)
                changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
                self.assertFalse(changed-{'ITER','OUTPUT_FILES','VOLUME_OUTPUT','MAX_UPDATE_FLOW'})
                self.assertEqual(after['ITER'],'3');self.assertEqual(after['CFL_NUMBER'],'2.0')
                self.assertEqual(after['MAX_UPDATE_FLOW'],str(limit));self.assertIn('TIMESTEP',after['VOLUME_OUTPUT'])
            self.assertEqual({k for k in configs[0].keys()|configs[1].keys() if configs[0].get(k)!=configs[1].get(k)},{'MAX_UPDATE_FLOW'})

    def test_undeclared_limit_or_duplicate_option_rejected(self):
        text=(SOURCE/'case.cfg').read_text()
        with self.assertRaises(ValueError):configuration(text,10.)
        with self.assertRaises(ValueError):configuration(text+'\nMAX_UPDATE_FLOW= .2\nMAX_UPDATE_FLOW= 1\n',.2)
