"""Explicit downstream authorization for fully checked direct-G1 source blades."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from verify_helical_candidate import artifact_sha256
from finished_body_gate import LIMITS

def authorize(source,write=True):
 inputs=json.loads((source/'inputs.json').read_text())
 if inputs.get('construction')!='direct_g1_surface_v1':raise ValueError('Direct G1 source required')
 native=json.loads((source/'validation.json').read_text());finished=json.loads((source/'finished_body.json').read_text());joins=json.loads((source/'native_join_checks_v2.json').read_text());independent=json.loads((source/'independent_projection_checks_v2.json').read_text());surface=json.loads((source/'surface_definition.json').read_text())
 solid=native['solid'];limit=inputs['design']['outer_radius_limit_mm']
 failures=[]
 if native['status']!='native_solid_created' or solid['body_count']!=1 or solid['fault_count'] or not solid['rebuild_result'] or not np.isfinite(solid['volume_m3']) or solid['volume_m3']<=0:failures.append('native_validity')
 if not finished['accepted_experimental_blade'] or finished['failures'] or finished['tolerances']!=LIMITS:failures.append('finished_body_gate')
 if native['outer_radius_limit_mm']!=limit or finished['outer_radius_limit_mm']!=limit or not np.isfinite(finished['conservative_radius_upper_mm']) or finished['conservative_radius_upper_mm']>limit:failures.append('radial_envelope')
 for group in ['guide','original_profile','skin']:
  value=finished['max_errors_mm'][group]
  if not np.isfinite(value) or value>LIMITS[group+'_mm']:failures.append(group+'_fidelity')
 if not np.isfinite(finished['max_normal_error_deg']) or finished['max_normal_error_deg']>LIMITS['normal_deg']:failures.append('normal_fidelity')
 if not joins['passed'] or joins['tested_smooth_edges']!=7 or joins['normal_sample_count']!=63 or not np.isfinite(joins['max_normal_mismatch_deg']) or joins['max_normal_mismatch_deg']>1e-4:failures.append('native_joins')
 values=[independent['max_forward_distance_mm'],independent['max_reverse_distance_mm'],independent['max_reverse_normal_error_deg']]
 if not independent['passed'] or not np.all(np.isfinite(values)) or max(values[:2])>1e-6 or values[2]>.001:failures.append('independent_export')
 if not surface['ocp_valid_solid'] or any(not np.isfinite(r['max_sampled_pole_position_error_mm']) or r['max_sampled_pole_position_error_mm']>1e-8 for r in surface['fit_checks']):failures.append('equation_surface_fit')
 for name,digest in {**native['sha256'],**finished['sha256']}.items():
  if artifact_sha256(source/name)!=digest:raise ValueError('Source fingerprint mismatch: '+name)
 canonical=artifact_sha256(source/'reconstructed_blade.SLDPRT')
 if canonical!=finished['native_sha256'] or canonical!=joins['native_sha256']:failures.append('native_check_binding')
 if failures:raise ValueError('Direct source rejected: '+', '.join(failures))
 names=set(native['sha256'])|set(finished['sha256'])|{'surface_definition.json','finished_body.json','native_join_checks_v2.json','independent_projection_checks_v2.json'}
 report={'accepted_native_blade_and_radius':True,'construction':'direct_g1_surface_v1','design':inputs['design'],'conservative_radius_upper_mm':finished['conservative_radius_upper_mm'],'source_native_filename':source.name+'.SLDPRT','scope':'Typed downstream authorization of native, finished-body, native-join, independent-export and fixed-radius evidence. Does not accept rotor/support geometry.','sha256':{name:artifact_sha256(source/name) for name in sorted(names)}}
 path=source/'direct_rotor_source.json'
 if write:
  if path.exists() and json.loads(path.read_text())!=report:raise ValueError('Preserve mismatched prior authorization')
  if not path.exists():path.write_text(json.dumps(report,indent=2))
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('run');a=p.parse_args()
 if not a.run.isalnum():p.error('Use an alphanumeric run')
 print(json.dumps(authorize(ROOT/'output/native_loft_reconstruction'/a.run),indent=2))
