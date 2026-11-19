import tempfile
from pathlib import Path
import unittest
from aero.e387_high_cfl_long import PILOT,configuration,study_guard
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
