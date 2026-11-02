"""Read native CAD without saving; retain feature dimensions and sampled topology."""
from pathlib import Path
import json, hashlib, math, csv
import pythoncom
import win32com.client as w
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports'/'helical_baseline'
OUT.mkdir(parents=True,exist_ok=True)
def get(o,n):
    v=getattr(o,n)
    return v() if callable(v) and not hasattr(v,'_oleobj_') else v
def attempt(f):
    try: return f()
    except Exception as e: return {'error':str(e)}
def curve_points(curve,lo,hi,n=201):
    return [list(curve.Evaluate2(float(t),0))[:3] for t in np.linspace(lo,hi,n)]
def feature_record(f):
    r={'name':f.Name,'type':get(f,'GetTypeName2'),'dimensions':[]}
    d=attempt(lambda:get(f,'GetFirstDisplayDimension'))
    seen_dims=set()
    while d and not isinstance(d,dict):
        dim=attempt(lambda:d.GetDimension2(0))
        if dim and not isinstance(dim,dict):
            name=attempt(lambda:dim.FullName)
            if isinstance(name,str) and name in seen_dims: break
            if isinstance(name,str):seen_dims.add(name)
            r['dimensions'].append({'name':name,'value_SI':attempt(lambda:dim.SystemValue),'type':attempt(lambda:get(dim,'GetType'))})
        d=attempt(lambda:get(f,'GetNextDisplayDimension') if False else f.GetNextDisplayDimension(d))
    if r['type']=='Helix':
        definition=attempt(lambda:get(f,'GetDefinition'))
        if definition and not isinstance(definition,dict):
            r['helix_definition']={n:attempt(lambda n=n:get(definition,n)) for n in ['DefinedBy','Height','Pitch','Revolution','StartingAngle','Clockwise','ReverseDirection','PitchCount','Taper','TaperAngle','TaperOutward']}
    if r['type']=='RefPlane':
        plane=attempt(lambda:get(f,'GetSpecificFeature2'))
        if plane and not isinstance(plane,dict):
            r['plane_transform']=attempt(lambda:list(get(get(plane,'Transform'),'ArrayData')))
    if 'ProfileFeature' in r['type'] or r['type'] in ['3DProfileFeature']:
        sk=attempt(lambda:get(f,'GetSpecificFeature2'))
        if sk and not isinstance(sk,dict):
            r['model_to_sketch_transform']=attempt(lambda:list(get(get(sk,'ModelToSketchTransform'),'ArrayData')))
            r['segments']=[]
            for seg in get(sk,'GetSketchSegments') or []:
                q={'type':get(seg,'GetType')}
                c=attempt(lambda:get(seg,'GetCurve'))
                if c and not isinstance(c,dict):
                    lo=w.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_R8,0.)
                    hi=w.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_R8,0.)
                    cl=w.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_BOOL,False)
                    pe=w.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_BOOL,False)
                    try:
                        c.GetEndParams(lo,hi,cl,pe)
                        q['points_sketch_m']=curve_points(c,lo.value,hi.value)
                    except Exception as e: q['error']=str(e)
                r['segments'].append(q)
    children=[]
    ch=attempt(lambda:get(f,'GetFirstSubFeature'))
    while ch and not isinstance(ch,dict):
        children.append(feature_record(ch))
        ch=attempt(lambda:get(ch,'GetNextSubFeature'))
    if children:r['children']=children
    return r
def inspect(app,path):
    before=hashlib.sha256(path.read_bytes()).hexdigest()
    err=w.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    warn=w.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
    m=app.OpenDoc6(str(path),1,3,'',err,warn)
    if m is None: raise RuntimeError(f'Open failed {path}: {err.value}')
    result={'file':str(path),'length_unit':'m','angle_unit':'rad','open_error':err.value,'open_warning':warn.value,'features':[],'bodies':[]}
    f=get(m,'FirstFeature')
    while f:
        print('Feature:',f.Name,flush=True)
        result['features'].append(feature_record(f)); f=get(f,'GetNextFeature')
    for body in m.GetBodies2(0,False) or []:
        print('Body:',body.Name,flush=True)
        b={'name':body.Name,'approx_box_m':list(get(body,'GetBodyBox')),'mass_properties_density_1':list(body.GetMassProperties(1.0)),'faces':[],'edges':[]}
        for face in get(body,'GetFaces') or []:
            surf=get(face,'GetSurface')
            r={'surface_type':get(surf,'Identity'),'area_m2':get(face,'GetArea')}
            for name in ['IsCylinder','IsPlane','IsCone','IsSphere','IsTorus']:
                if attempt(lambda:get(surf,name)) is True:
                    r['kind']=name[2:]
                    prop={'IsCylinder':'CylinderParams','IsPlane':'PlaneParams','IsCone':'ConeParams','IsSphere':'SphereParams','IsTorus':'TorusParams'}[name]
                    r['parameters']=attempt(lambda:list(get(surf,prop)))
            b['faces'].append(r)
        for edge in get(body,'GetEdges') or []:
            p=attempt(lambda:list(get(edge,'GetCurveParams2')))
            r={'parameters':p}
            if isinstance(p,list):
                c=get(edge,'GetCurve')
                r['curve_type']=get(c,'Identity')
                r['points_m']=attempt(lambda:curve_points(c,p[6],p[7]))
            b['edges'].append(r)
        result['bodies'].append(b)
    result['sha256_before']=before
    result['sha256_after']=hashlib.sha256(path.read_bytes()).hexdigest()
    result['unchanged']=result['sha256_after']==before
    target=OUT/(path.stem+'.json');target.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'report':str(target),'features':len(result['features']),'bodies':[{'name':b['name'],'faces':len(b['faces']),'edges':len(b['edges']),'box':b['approx_box_m']} for b in result['bodies']],'unchanged':result['unchanged']}),flush=True)
    return result
if __name__=='__main__':
    app=w.GetActiveObject('SldWorks.Application')
    for name in ['vawt_verified.SLDPRT','vawt base_verified.SLDPRT']:
        inspect(app,ROOT/'output'/'verified_assembly'/name)
