from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from aero.su2_backend import run


class GuardedRunTests(unittest.TestCase):
    def test_guard_terminates_owned_child_and_cannot_promote_success_banner(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); cfg=root/'input.cfg'; cfg.write_text('ITER= 10\n'); mesh=root/'mesh.su2'; mesh.write_text('test mesh')
            class Process:
                calls=0;terminated=False
                def __enter__(self):return self
                def __exit__(self,*args):return False
                def wait(self,timeout):
                    self.calls+=1
                    if self.calls==1:raise subprocess.TimeoutExpired('fake',timeout)
                    return 0
                def terminate(self):self.terminated=True
            proc=Process()
            def spawn(command,**kwargs):
                (Path(kwargs['cwd'])/'history.csv').write_text('CL,CD\n0.5,0.02\n')
                kwargs['stdout'].write('Release 8.6.0 "Harrier"\nExit Success (SU2_CFD)\n')
                return proc
            with patch('aero.su2_backend.subprocess.Popen',side_effect=spawn):
                result=run(sys.executable,cfg,mesh,root/'run',stop_condition=lambda folder:'Five consecutive inner misses')
            self.assertTrue(proc.terminated);self.assertEqual(result['status'],'failed')
            self.assertEqual(result['stop_reason'],'Five consecutive inner misses')
            self.assertTrue((root/'run/run.json').exists());self.assertIsNone(result['metrics'])
            self.assertFalse(result['aerodynamic_validated'])

    def test_nonfinite_history_retains_explicit_failed_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cfg=root/'input.cfg';cfg.write_text('ITER= 1\n');mesh=root/'mesh.su2';mesh.write_text('test mesh')
            def launch(command,**kwargs):
                (Path(kwargs['cwd'])/'history.csv').write_text('CL,CD\nnan,0.02\n')
                kwargs['stdout'].write('Release 8.6.0 "Harrier"\nExit Success (SU2_CFD)\n')
                return subprocess.CompletedProcess(command,0)
            with patch('aero.su2_backend.subprocess.run',side_effect=launch):
                result=run(sys.executable,cfg,mesh,root/'run')
            self.assertEqual(result['status'],'failed');self.assertEqual(result['history_error'],'Nonfinite solver history')
            self.assertTrue((root/'run/run.json').exists());self.assertIsNone(result['final_history'])
            self.assertFalse(result['actual_design_eligible'])
