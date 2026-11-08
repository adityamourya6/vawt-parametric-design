"""Change one parameter at a time in separately labelled diagnostic controls."""
import copy
import json
from pathlib import Path
import sys

import win32com.client as win32

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from helical_design import load_design
from run_native_loft import build_profiles,get0


def main():
    try:
        app=win32.GetActiveObject('SldWorks.Application')
    except Exception:
        app=win32.Dispatch('SldWorks.Application')
        app.Visible=True
        app.UserControl=True
    previous=bool(app.CommandInProgress)
    definitions=ROOT/'designs/helical_failure_controls_20261107'
    definitions.mkdir(exist_ok=False)
    records=[]
    try:
        app.CommandInProgress=True
        for number in [3,4,5,6]:
            case=f'doe1105c{number:02}'
            original=load_design(ROOT/f'designs/helical_sweep_20261105/{case}.json')
            for field,value,suffix in [('thickness_ratio_multiplier',1.,'kt1'),('twist_distribution',0.,'a0')]:
                design=copy.deepcopy(original)
                run=f'audit1107c{number:02}{suffix}'
                design['name']=run
                design['parameters'][field]=value
                path=definitions/f'{run}.json'
                path.write_text(json.dumps(design,indent=2))
                record={'source_case':case,'run':run,'changed_parameter':field,'old':original['parameters'][field],'new':value,
                        'guide_representation':'same dependent 101-node spline family, forced also at a=0',
                        'profile_representation':'three rational/cubic splines, forced also at k_t=1',
                        'scope':'One-parameter causal control, not a recovery of unchanged original geometry.'}
                try:
                    build_profiles(app,run,True,path,force_rational=True,force_spline_guide=True)
                    record['native_solid_created']=True
                except Exception as exc:
                    record['native_solid_created']=False
                    record['error']=str(exc)
                records.append(record)
                doc=app.ActiveDoc
                if doc is not None:
                    title=get0(doc,'GetTitle');saved=get0(doc,'GetPathName')
                    if saved and Path(saved).is_relative_to(ROOT/'output/native_loft_reconstruction'/run):
                        app.CloseDoc(saved)
                    elif not saved and title.startswith('Part'):
                        # Save/close only the fresh generated part identified by its own log.
                        from run_helical_sweep import save_failed_trial
                        save_failed_trial(app,run)
                        app.CloseDoc(get0(doc,'GetPathName') or title)
                print('CONTROL',case,suffix,record['native_solid_created'],flush=True)
    finally:
        app.CommandInProgress=previous
    target=ROOT/'output/helical_failure_audit/20261105/parameter_controls.json'
    target.write_text(json.dumps(records,indent=2))


if __name__=='__main__':
    main()
