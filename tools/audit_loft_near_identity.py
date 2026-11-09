"""Serial near-identity and lower-twist controls; never changes frozen inputs."""
import copy
import json
from pathlib import Path
import sys
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from helical_design import load_design
from run_native_loft import build_profiles,get0
from run_helical_sweep import save_failed_trial

def main():
    app=win32.Dispatch('SldWorks.Application')
    previous=bool(app.CommandInProgress)
    folder=ROOT/'designs/helical_failure_controls_20261109'
    folder.mkdir(exist_ok=False)
    target=ROOT/'output/helical_failure_audit/20261105/near_identity_controls.json'
    if target.exists():
        raise FileExistsError(target)
    rows=[]
    try:
        app.CommandInProgress=True
        for number in (3,4,5,6):
            case=f'doe1105c{number:02}'
            source=load_design(ROOT/f'designs/helical_sweep_20261105/{case}.json')
            for field,value,suffix in [('thickness_ratio_multiplier',.9999,'thin'),('thickness_ratio_multiplier',1.0001,'thick'),('total_twist_deg',90.,'twist90')]:
                run=f'audit1109c{number:02}{suffix}'
                design=copy.deepcopy(source)
                design['name']=run
                design['parameters'][field]=value
                path=folder/f'{run}.json'
                path.write_text(json.dumps(design,indent=2))
                row={'case':case,'run':run,'changed_parameter':field,'old':source['parameters'][field],'new':value,'scope':'Changed-geometry causal control; not production recovery or full envelope acceptance.'}
                try:
                    build_profiles(app,run,True,path,force_rational=True,force_spline_guide=True)
                    row['native_solid_created']=True
                except Exception as exc:
                    row['native_solid_created']=False
                    row['error']=str(exc)
                    save_failed_trial(app,run)
                finally:
                    doc=app.ActiveDoc
                    if doc is not None:
                        saved=get0(doc,'GetPathName')
                        if saved and Path(saved).is_relative_to(ROOT/'output/native_loft_reconstruction'/run):
                            app.CloseDoc(saved)
                rows.append(row)
                target.write_text(json.dumps(rows,indent=2))
                print('CONTROL',run,row['native_solid_created'],flush=True)
    finally:
        app.CommandInProgress=previous

if __name__=='__main__':
    main()
