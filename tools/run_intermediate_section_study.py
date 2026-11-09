"""Regenerate the same eleven frozen designs using dependent sections, serially."""
import json
import argparse
from pathlib import Path
import sys
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_native_loft import build_profiles,get0
from run_helical_sweep import save_failed_trial,documents,cleanup
from verify_helical_candidate import artifact_sha256

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--batch', default='20261109b')
 parser.add_argument('--prefix', default='sectionsb1109')
 parser.add_argument('--section-count', type=int, default=9)
 parser.add_argument('--cases', nargs='+', default=['base']+[f'c{i:02}' for i in range(1,11)])
 parser.add_argument('--smooth', action='store_true')
 args=parser.parse_args()
 if not args.batch.isalnum() or not args.prefix.isalnum():parser.error('Use alphanumeric identifiers')
 if args.section_count<5 or args.section_count%2!=1:parser.error('Use an odd section count >=5')
 if not set(args.cases)<=set(['base']+[f'c{i:02}' for i in range(1,11)]):parser.error('Use frozen case suffixes')
 app=win32.Dispatch('SldWorks.Application');app.Visible=True;app.UserControl=True
 previous=bool(app.CommandInProgress)
 out=ROOT/'output/intermediate_section_study'/args.batch
 out.mkdir(parents=True,exist_ok=False)
 rows=[]
 try:
  app.CommandInProgress=True
  for suffix in args.cases:
   case='doe1105'+suffix;run=args.prefix+suffix
   design=ROOT/'designs/helical_sweep_20261105'/(case+'.json')
   before=documents(app)
   row={'case':case,'run':run,'section_count':args.section_count,'input_sha256':artifact_sha256(design),'native_solid_created':False}
   try:
    build_profiles(app,run,True,design,force_rational=True,force_spline_guide=True,section_count=args.section_count,smooth_sections=args.smooth)
    row['native_solid_created']=True
   except Exception as exc:
    row['error']=str(exc)
    save_failed_trial(app,run)
   finally:
    rows.append(row)
    (out/'results.json').write_text(json.dumps(rows,indent=2))
    cleanup(app,before,run,out,run)
   print('CASE',case,row,flush=True)
 finally:
  app.CommandInProgress=previous

if __name__=='__main__':main()
