"""Build controlled direct-surface STEP candidates from frozen C03/default inputs."""
import json
import argparse
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from helical_design import load_design,derived
from profile_placement import extract_profiles
from helical_thickness import deform_profiles
from helical_smooth_sections import SmoothSections
from helical_direct_surface import build_solid
from verify_helical_candidate import artifact_sha256

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--prefix',default='directg11109');parser.add_argument('--cases',nargs='+',default=['base','c03']);args=parser.parse_args()
 if not args.prefix.isalnum() or not set(args.cases)<=set(['base']+[f'c{i:02}' for i in range(1,11)]):parser.error('Use alphanumeric prefix and frozen case suffixes')
 for suffix in args.cases:
  case='doe1105'+suffix;run=args.prefix+suffix
  out=ROOT/'output/native_loft_reconstruction'/run;out.mkdir(parents=True,exist_ok=True)
  if (out/"equation_blade.step").exists():raise FileExistsError("Preserve existing generated STEP")
  path=ROOT/'designs/helical_sweep_20261105'/(case+'.json')
  design=load_design(path);controls=derived(design);source,_=extract_profiles()
  refs=deform_profiles(source,controls['chord_scale'],controls['thickness_ratio_multiplier'],True)
  law=SmoothSections(refs,controls['settings'])
  inputs={'design':design,'derived':controls,'settings':controls['settings'],'profiles':law.profiles(9),'section_count':9,'construction':'direct_g1_surface_v1','source_input_sha256':artifact_sha256(path),'scope':'Explicit equation surface built as STEP, to be independently checked after SolidWorks import. Historical loft baseline not replaced.'}
  input_path=out/'inputs.json'
  if input_path.exists() and json.loads(input_path.read_text())!=inputs:raise ValueError('Existing inputs differ')
  if not input_path.exists():input_path.write_text(json.dumps(inputs,indent=2))
  build_solid(law,out)
  print('DIRECT_STEP',case,flush=True)
if __name__=='__main__':main()
