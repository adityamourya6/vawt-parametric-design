import tempfile
from pathlib import Path
import unittest
from aero.e387_ilu_probe import SOURCE,configuration,assess_candidate
from aero.su2_continuation_report import options


class ILUProbeConfigTests(unittest.TestCase):
    def test_only_preconditioner_varies_in_pair(self):
        source=(SOURCE/'case.cfg').read_text();configs=[]
        with tempfile.TemporaryDirectory() as d:
            for prec in ['LU_SGS','ILU']:
                p=Path(d)/'case.cfg';p.write_text(configuration(source,prec));configs.append(options(p))
            a,b=configs
            self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'LINEAR_SOLVER_PREC'})
            for c in configs:
                self.assertEqual(c['LINEAR_SOLVER_ERROR'],'1E-6');self.assertEqual(c['LINEAR_SOLVER_ITER'],'80')
                self.assertEqual(c['CFL_NUMBER'],'20.0');self.assertEqual(c['LINEAR_SOLVER_ILU_FILL_IN'],'0')
        with self.assertRaises(ValueError):configuration(source,'JACOBI')
        with self.assertRaises(ValueError):configuration(source+'\nLINEAR_SOLVER_PREC= ILU\n','ILU')

    def test_fewer_iterations_alone_cannot_pass(self):
        a={'flow_linear_total':100,'seconds':100,'feasible':True}
        b={'flow_linear_total':50,'seconds':110,'feasible':True}
        self.assertFalse(assess_candidate(a,b,0,0,0)['promising_efficiency_candidate'])
        b['seconds']=50
        self.assertTrue(assess_candidate(a,b,0,0,0)['promising_efficiency_candidate'])
        self.assertFalse(assess_candidate(a,b,1e-3,0,0)['promising_efficiency_candidate'])
        b['feasible']=False
        self.assertFalse(assess_candidate(a,b,0,0,0)['promising_efficiency_candidate'])
