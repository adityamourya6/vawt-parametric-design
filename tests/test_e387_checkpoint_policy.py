import gzip
import hashlib
import json
from pathlib import Path
import unittest
from aero.e387_checkpoint_policy import SOURCE
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options

ROOT=Path('output/e387_checkpoint_policy/20261116/matched3')


class CheckpointPolicyTests(unittest.TestCase):
    def test_matched_inputs_exact_histories_and_numbered_states(self):
        spec=json.loads((ROOT/'experiment.json').read_text()); report=json.loads((ROOT/'analysis.json').read_text())
        self.assertTrue(report['io_policy_verified']); self.assertTrue(all(report['source_preserved'].values()))
        for name,sha in spec['source_sha256'].items(): self.assertEqual(binary_hash(SOURCE/name),sha)
        self.assertEqual(read_history(ROOT/'control/history.csv'),read_history(ROOT/'numbered/history.csv'))
        for label in ['control','numbered']:
            folder=ROOT/label; batch=json.loads((folder/'run.json').read_text())
            self.assertEqual(batch['status'],'batch_completed'); self.assertEqual(batch['history_rows'],3)
            self.assertEqual(batch['threads'],1); self.assertEqual(batch['iteration_offset'],1008)
            self.assertEqual(batch['executable_sha256'],spec['executable_sha256'])
            self.assertEqual(binary_hash(folder/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
            self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(),spec['mesh_sha256'])
            for name in ['case.cfg','restart_input.dat']: self.assertEqual(binary_hash(folder/name),batch['input_sha256'][name])
        self.assertEqual(binary_hash(ROOT/'control/restart_flow.dat'),binary_hash(ROOT/'numbered/restart_flow.dat'))
        self.assertEqual(binary_hash(ROOT/'control/surface_flow.vtk'),binary_hash(ROOT/'numbered/surface_flow.vtk'))
        for entry in report['snapshots']:
            self.assertEqual(entry['completed_branch_updates'],entry['local_inner_iter']+1)
            self.assertEqual(entry['completed_lineage_updates'],1008+entry['completed_branch_updates'])
            for key in ['restart','wall']:
                self.assertEqual(binary_hash(ROOT/'numbered'/entry[key+'_file']),entry[key+'_sha256'])
            inspect_restart(ROOT/'numbered'/entry['restart_file'],175775)
        self.assertEqual(report['long_run_expected_inner_indices'],[100,200,300])
        self.assertEqual(report['long_run_expected_completed_branch_updates'],[101,201,301])
        self.assertIsNone(report['qualified_coefficients']); self.assertFalse(report['aerodynamic_validated'])

    def test_source_audit_and_output_only_options(self):
        audit=json.loads((ROOT/'source_audit.json').read_text()); spec=json.loads((ROOT/'experiment.json').read_text())
        self.assertEqual(binary_hash(ROOT/'source_audit.json'),spec['source_audit_sha256'])
        old=json.loads(Path('output/e387_lowmach_audit/20261116/audit.json').read_text())
        expected=next(s['sha256'] for s in old['sources'] if s['url'].endswith('/CConfig.cpp'))
        self.assertEqual(next(s['sha256'] for s in audit if s['url'].endswith('/CConfig.cpp')),expected)
        a,b=options(ROOT/'control/case.cfg'),options(ROOT/'numbered/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'OUTPUT_WRT_FREQ','WRT_RESTART_OVERWRITE','WRT_SURFACE_OVERWRITE'})
        self.assertEqual(a['LINEAR_SOLVER_ITER'],'80'); self.assertEqual(a['CFL_NUMBER'],'2.0')
        self.assertEqual(b['WRT_RESTART_OVERWRITE'],'NO'); self.assertEqual(b['WRT_SURFACE_OVERWRITE'],'NO')
