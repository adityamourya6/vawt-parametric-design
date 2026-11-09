"""Confirm the preserved historical default can still be freshly regenerated."""
import argparse
from pathlib import Path
import sys
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_native_loft import build_profiles
from run_helical_sweep import documents,cleanup

def main():
 p=argparse.ArgumentParser();p.add_argument('--run',required=True);args=p.parse_args()
 if not args.run.isalnum():p.error('Use a new alphanumeric run name')
 app=win32.Dispatch('SldWorks.Application');prior=bool(app.CommandInProgress);before=documents(app)
 folder=ROOT/'output/direct_surface_studies/legacy_regeneration';folder.mkdir(parents=True,exist_ok=True)
 try:
  app.CommandInProgress=True
  build_profiles(app,args.run,True,ROOT/'designs/helical_sweep_20261105/doe1105base.json')
 finally:
  cleanup(app,before,args.run,folder,args.run)
  app.CommandInProgress=prior
if __name__=='__main__':main()
