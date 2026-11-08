"""Join successful two-profile guided spans without changing frozen parameters."""
import json
import argparse
from pathlib import Path
import sys

import numpy as np
import pythoncom
import win32com.client as win32

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_helical_supports import boolean
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch',default='joined2')
    args=parser.parse_args()
    if not args.batch.isalnum():
        parser.error('Use a new alphanumeric batch name')
    try:
        app=win32.GetActiveObject('SldWorks.Application')
    except Exception:
        app=win32.Dispatch('SldWorks.Application')
        app.Visible=True
        app.UserControl=True
    previous=bool(app.CommandInProgress)
    results=[]
    errors=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    warnings=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    null=win32.VARIANT(pythoncom.VT_DISPATCH,None)
    try:
        app.CommandInProgress=True
        for number in [3,4]:
            case=f'doe1105c{number:02}'
            base=ROOT/'output/helical_failure_audit/20261105'
            out=base/args.batch/case
            out.mkdir(parents=True,exist_ok=False)
            parts=[]
            for mode in ['topPair','bottomPair']:
                path=base/'pairs'/case/mode/f'{case}_{mode}.SLDPRT'
                doc=app.OpenDoc6(str(path),1,1,'',errors,warnings)
                if doc is None:
                    raise RuntimeError('Pair part unavailable')
                body=doc.GetBodies2(0,False)[0]
                y=[]
                for sign in [-1.,1.]:
                    extreme=body.GetExtremePoint(0.,sign,0.,0.,0.,0.)
                    if not extreme[0]:
                        raise RuntimeError('Height query failed')
                    y.append(float(extreme[2])*1000)
                expected=[205.,410.] if mode=='topPair' else [0.,205.]
                if not np.allclose(y,expected,atol=1e-5,rtol=0):
                    raise RuntimeError(f'Wrong span height: {y}')
                parts.append((doc,body,path,y))
            united=boolean(parts[0][1],parts[1][1],15903)
            if len(united)!=1 or get0(united[0],'Check3').Count:
                raise RuntimeError('Span union is not one valid solid')
            doc=app.NewDocument(r'C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\Part.PRTDOT',0,0.,0.)
            feature=doc.CreateFeatureFromBody3(united[0],False,0)
            if feature is None or not doc.ForceRebuild3(False):
                raise RuntimeError('Joined diagnostic import failed')
            body=doc.GetBodies2(0,False)[0]
            h=[]
            for angle in np.arange(72)*2*np.pi/72:
                direction=np.array([np.cos(angle),0.,np.sin(angle)])
                extreme=body.GetExtremePoint(*direction.tolist(),0.,0.,0.)
                if not extreme[0]:
                    raise RuntimeError('Radial support query failed')
                h.append(float(np.array(extreme[1:])@direction)*1000)
            upper=max(h)/np.cos(np.pi/72)+1e-6
            (out/'precheck.json').write_text(json.dumps({'native_solid_count':1,'fault_count':get0(body,'Check3').Count,'conservative_radius_upper_mm':upper,'span_heights_mm':[p[3] for p in parts],'boundary_checks_complete':False},indent=2))
            path=out/'joined_diagnostic.SLDPRT'
            for target in [path,out/'joined_diagnostic.igs']:
                if not doc.Extension.SaveAs(str(target),0,1,null,errors,warnings) or errors.value:
                    raise RuntimeError('Joined diagnostic save failed')
            template=(ROOT/'tools/audit_recovered_loft_boundary.swb').read_text(encoding='ascii')
            values={'@TARGET@':str(path),'@SOURCE@':str(parts[0][2]),'@OUTPUT@':str(out/'boundary_samples.csv'),'@ERROR@':str(out/'boundary_error.txt')}
            for key,value in values.items():
                template=template.replace(key,'"'+value.replace('"','""')+'"')
            macro=out/'sample_boundary.swb'
            macro.write_text(template,encoding='ascii')
            if not app.RunMacro(str(macro),'','main') or (out/'boundary_error.txt').exists():
                raise RuntimeError('Joined boundary diagnostic failed')
            samples=np.loadtxt(out/'boundary_samples.csv',delimiter=',')
            guide=samples[samples[:,0]==0,-1]
            profiles=samples[samples[:,0]!=0,-1]
            if len(guide)!=1001 or len(profiles)!=909 or not np.all(np.isfinite(samples)):
                raise RuntimeError('Missing boundary samples')
            report={'case':case,'parameters':json.loads((ROOT/f'designs/helical_sweep_20261105/{case}.json').read_text())['parameters'],
                    'native_solid_count':1,'fault_count':get0(body,'Check3').Count,'span_heights_mm':[p[3] for p in parts],
                    'guide_samples':len(guide),'profile_samples':len(profiles),
                    'max_guide_boundary_error_mm':float(guide.max()),'max_profile_boundary_error_mm':float(profiles.max()),
                    'radial_support_directions':72,'conservative_radius_upper_mm':upper,'outer_radius_limit_mm':137.9674914715258,
                    'clearance_mm':137.9674914715258-upper,
                    'constraint_checks_passed':bool(guide.max()<=1e-4 and profiles.max()<=1e-7 and upper<=137.9674914715258),
                    'scope':'Diagnostic union of two guided lofts through unchanged original profiles and guide. Midspan smoothness, original three-profile interpolation, rotor/support checks and production suitability are not certified. No automatic fallback or original result replacement.',
                    'sha256':{name:artifact_sha256(out/name) for name in ['joined_diagnostic.SLDPRT','joined_diagnostic.igs','boundary_samples.csv']}}
            (out/'joined.json').write_text(json.dumps(report,indent=2))
            results.append(report)
            print(case,report['constraint_checks_passed'],guide.max(),profiles.max(),upper,flush=True)
            app.CloseDoc(str(path))
            for source_doc,_,source_path,_ in parts:
                app.CloseDoc(str(source_path))
    finally:
        app.CommandInProgress=previous
    (ROOT/'output/helical_failure_audit/20261105'/args.batch/'summary.json').write_text(json.dumps(results,indent=2))


if __name__=='__main__':
    main()
