from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from aero.continue_e387 import stitch
from aero.su2_backend import run,binary_hash


class RestartTests(unittest.TestCase):
    def test_restart_input_is_separate_from_next_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name,data in [('solver.exe',b'fake tool'),('case.cfg',b'ITER= 10\nRESTART_SOL= NO\n'),('mesh.su2',b'mesh'),('old.dat',b'old state')]:
                (root/name).write_bytes(data)
            def fake_run(command,**kwargs):
                out=Path(kwargs['cwd']);kwargs['stdout'].write('Release 8.6.0 "Harrier"\nExit Success (SU2_CFD)\n')
                (out/'history.csv').write_text('Inner_Iter,CL,CD\n0,.5,.01\n')
                (out/'restart_flow.dat').write_bytes(b'new state')
                return SimpleNamespace(returncode=0)
            with patch('aero.su2_backend.subprocess.run',side_effect=fake_run):
                result=run(root/'solver.exe',root/'case.cfg',root/'mesh.su2',root/'run',
                    restart_source=root/'old.dat',iteration_offset=1001)
            self.assertEqual((root/'run/restart_input.dat').read_bytes(),b'old state')
            self.assertEqual((root/'run/restart_flow.dat').read_bytes(),b'new state')
            self.assertEqual(result['input_sha256']['restart_input.dat'],binary_hash(root/'old.dat'))
            self.assertIn('SOLUTION_FILENAME= restart_input',(root/'run/case.cfg').read_text())
            self.assertEqual(result['iteration_offset'],1001)
            self.assertIsNone(result['metrics'])

    def test_stitch_preserves_raw_indices_and_rejects_wrong_offsets(self):
        a=[{'Inner_Iter':i,'CL':i} for i in range(3)]
        b=[{'Inner_Iter':i,'CL':10+i} for i in range(2)]
        result=stitch(a,b,3)
        self.assertEqual([r['Inner_Iter'] for r in result],list(range(5)))
        self.assertEqual([r['Inner_Iter'] for r in b],[0,1])
        self.assertEqual([r['CL'] for r in result],[0,1,2,10,11])
        with self.assertRaises(ValueError):stitch(a,b,2)
        with self.assertRaises(ValueError):stitch(a,[{'Inner_Iter':1}],3)

    def test_invalid_continuation_controls_do_not_launch(self):
        for kwargs in [{'iteration_offset':1},{'iteration_offset':-1},{'iterations':0},{'threads':True}]:
            with self.assertRaises(ValueError):run('missing','missing','missing','missing',**kwargs)

    def test_diagnostic_history_groups_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name,data in [('solver.exe',b'fake tool'),('case.cfg',b'ITER= 10\n'),('mesh.su2',b'mesh')]:
                (root/name).write_bytes(data)
            def fake_run(command,**kwargs):
                out=Path(kwargs['cwd'])
                self.assertIn('HISTORY_OUTPUT= (ITER, RMS_RES, AERO_COEFF, LINSOL, CFL_NUMBER)',
                              (out/'case.cfg').read_text())
                kwargs['stdout'].write('Release 8.6.0 "Harrier"\nExit Success (SU2_CFD)\n')
                (out/'history.csv').write_text('Inner_Iter,CL,CD\n0,.5,.01\n')
                return SimpleNamespace(returncode=0)
            with patch('aero.su2_backend.subprocess.run',side_effect=fake_run):
                result=run(root/'solver.exe',root/'case.cfg',root/'mesh.su2',root/'run',
                           history_fields=('ITER','RMS_RES','AERO_COEFF','LINSOL','CFL_NUMBER'))
            self.assertEqual(result['status'],'batch_completed')

    def test_invalid_history_request_is_rejected_before_output_creation(self):
        for fields in [(), 'ITER', ('ITER, BAD',), (None,)]:
            with self.assertRaises(ValueError):
                run('missing','missing','missing','missing',history_fields=fields)
