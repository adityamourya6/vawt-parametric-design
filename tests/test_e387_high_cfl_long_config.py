import tempfile
from pathlib import Path
import unittest
from aero.e387_high_cfl_long import PILOT,configuration,study_guard,checkpoint
from aero.su2_continuation_report import options
from aero.su2_backend import read_history


class HighCFLLongConfigTests(unittest.TestCase):
    def test_only_budget_output_change_from_pilot(self):
        text=(PILOT/'cfl200/case.cfg').read_text();before=options(PILOT/'cfl200/case.cfg')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'case.cfg';p.write_text(configuration(text));after=options(p)
            self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},{'ITER','OUTPUT_WRT_FREQ'})
            self.assertEqual(after['ITER'],'301');self.assertEqual(after['OUTPUT_WRT_FREQ'],'50')
        with self.assertRaises(ValueError):configuration(text.replace('CFL_NUMBER= 200.0','CFL_NUMBER= 20.0'))
        with self.assertRaises(ValueError):configuration(text+'\nRESTART_SOL= YES\n')

    def test_guard_accepts_pilot_and_rejects_replay_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'history.csv';p.write_bytes((PILOT/'cfl200/history.csv').read_bytes())
            self.assertIsNone(study_guard(Path(d)))
            rows=read_history(p);rows[0]['CL']+=.001
            import csv
            with p.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
            self.assertIn('replay mismatch',study_guard(Path(d)))

    def test_checkpoint_ignores_history_only_pilot_receipt(self):
        import csv,json
        from unittest.mock import patch
        rows=read_history(PILOT/'cfl200/history.csv')
        rows += [{**rows[-1],'Inner_Iter':float(i)} for i in range(10,51)]
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'run').mkdir();receipt=root/'verified_pilot10';receipt.mkdir()
            (receipt/'verification.json').write_text(json.dumps({'completed_prefix_records':10}))
            with (root/'run/history.csv').open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
            state={'state_sign_checks':{'finite':True}}
            with patch('aero.e387_high_cfl_long.protected',return_value={'fixture':True}), \
                 patch('aero.e387_high_cfl_long.monitor',return_value={'complete_records':52}), \
                 patch('aero.e387_high_cfl_long.snapshot',return_value=state):
                checkpoint(root,50)
            saved=json.loads((root/'verified_000050/verification.json').read_text())
            self.assertEqual(saved['state'],state)
            self.assertEqual(saved['inner_misses'],{'LinSolRes':0,'LinSolResTurb':0,'LinSolResTrans':0})
