from pathlib import Path
import tempfile
import unittest
from aero.monitor_su2_history import snapshot


class LiveMonitorTests(unittest.TestCase):
    def test_only_unterminated_tail_is_omitted(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'history.csv'
            path.write_text('Inner_Iter,CL,CD\n0,.5,.01\n1,.6,')
            result=snapshot(directory,3003)
            self.assertTrue(result['partial_last_record_omitted'])
            self.assertEqual(result['complete_records_observed'],1)
            self.assertEqual(result['global_last_iteration'],3003)
            self.assertFalse(result['rolling_screen_passed'])
            path.write_text('Inner_Iter,CL,CD\n0,nan,.01\n')
            with self.assertRaises(ValueError):snapshot(directory)
            path.write_text('Inner_Iter,CL,CD\n0,bad,.01\n')
            with self.assertRaises(ValueError):snapshot(directory)

    def test_absent_history_does_not_imply_completion(self):
        with tempfile.TemporaryDirectory() as directory:
            result=snapshot(directory)
            self.assertIsNone(result['global_last_iteration'])
            self.assertEqual(result['complete_records_observed'],0)
            self.assertFalse(result['aerodynamic_validated'])
