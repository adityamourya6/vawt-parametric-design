"""Strict polar provenance, immutable cache keys and bounded interpolation."""
from dataclasses import dataclass
import json
from pathlib import Path
import math
import numpy as np
from aero.geometry import digest

class PolarUnavailable(ValueError):pass

def finite(value,name):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):raise ValueError(name+' must be finite')
    return float(value)

@dataclass(frozen=True)
class PolarRequest:
    shape_id:str
    reynolds:float
    mach:float=0.
    ncrit:float=9.
    trip_top:float=1.
    trip_bottom:float=1.
    iterations:int=200
    panels:int=160
    alpha_deg:tuple=(0.,2.,4.,6.,-2.,-4.,-6.)
    def validate(self):
        if len(self.shape_id)!=64 or any(c not in '0123456789abcdef' for c in self.shape_id):raise ValueError('SHA256 shape id required')
        if finite(self.reynolds,'Re')<=0 or not 0<=finite(self.mach,'Mach')<1:raise ValueError('Invalid Re/Mach')
        if finite(self.ncrit,'ncrit')<=0:raise ValueError('Invalid transition setting')
        if not 0<finite(self.trip_top,'top trip')<=1 or not 0<finite(self.trip_bottom,'bottom trip')<=1:raise ValueError('Trip positions outside chord')
        if type(self.iterations) is not int or self.iterations<1 or type(self.panels) is not int or not 40<=self.panels<=300:raise ValueError('Invalid iteration/panel count')
        if not self.alpha_deg or len(set(self.alpha_deg))!=len(self.alpha_deg):raise ValueError('Unique requested angles required')
        for a in self.alpha_deg:
            if not -180<=finite(a,'alpha')<=180:raise ValueError('Angle outside declared range')
        return self
    def as_dict(self):
        self.validate();return {'shape_id':self.shape_id,'reynolds':float(self.reynolds),'mach':float(self.mach),'ncrit':float(self.ncrit),'trip_top':float(self.trip_top),'trip_bottom':float(self.trip_bottom),'iterations':self.iterations,'panels':self.panels,'alpha_deg':list(self.alpha_deg),'transition_model':'e_to_N','surface_condition':'smooth','angle_sequence_policy':'listed order; reset viscous initialization before each angle'}

def cache_key(request,backend):return digest({'request':request.as_dict(),'backend':backend,'contract':'raw_section_polar_v1'})

def validate_polar(data):
    req=data['request'];request=PolarRequest(**{**{k:req[k] for k in ['shape_id','reynolds','mach','ncrit','trip_top','trip_bottom','iterations','panels']},'alpha_deg':tuple(req['alpha_deg'])}).validate()
    if data.get('schema_version')!=1 or data.get('cache_key')!=cache_key(request,data['backend']):raise ValueError('Polar identity mismatch')
    rows=data['samples']
    if len(rows)!=len(request.alpha_deg) or {r['alpha_deg'] for r in rows}!=set(request.alpha_deg):raise ValueError('Missing or duplicate angle records')
    for row in rows:
        if row['status']=='converged':
            for key in ['cl','cd','cm']:finite(row[key],key)
            if row['cd']<0:raise ValueError('Negative drag coefficient')
        elif row['status'] in ['not_converged','backend_error','timeout']:
            if any(row.get(k) is not None for k in ['cl','cd','cm']) or not row.get('reason'):raise ValueError('Failed points require null coefficients and a reason')
        else:raise ValueError('Unknown polar sample status')
    return data

class PolarCache:
    def __init__(self,root):self.root=Path(root)
    def put(self,data):
        validate_polar(data);self.root.mkdir(parents=True,exist_ok=True);path=self.root/(data['cache_key']+'.json')
        if path.exists():
            if json.loads(path.read_text())!=data:raise ValueError('Refusing to overwrite different cached result')
        else:path.write_text(json.dumps(data,indent=2,allow_nan=False))
        return path
    def get(self,key):
        if len(key)!=64 or any(c not in '0123456789abcdef' for c in key):raise ValueError('Invalid cache key')
        return validate_polar(json.loads((self.root/(key+'.json')).read_text()))

class PolarFamily:
    def __init__(self,documents,diagnostic=False):
        if not documents:raise ValueError('At least one polar required')
        self.documents=sorted([validate_polar(d) for d in documents],key=lambda d:d['request']['reynolds'])
        if not diagnostic and any(d.get('aerodynamic_validated') is not True for d in self.documents):raise PolarUnavailable('Unvalidated polar data cannot be used for production evaluation')
        def policy(d):return {k:v for k,v in d['request'].items() if k not in ['reynolds','alpha_deg']},d['backend']
        if any(policy(d)!=policy(self.documents[0]) for d in self.documents):raise ValueError('Incompatible polar methods or section shapes')
        self.reynolds=np.array([d['request']['reynolds'] for d in self.documents])
        if len(set(self.reynolds))!=len(self.reynolds):raise ValueError('Duplicate Reynolds tables')
    def _alpha(self,document,alpha):
        rows=sorted(document['samples'],key=lambda r:r['alpha_deg']);angles=np.array([r['alpha_deg'] for r in rows])
        if alpha<angles[0] or alpha>angles[-1]:raise PolarUnavailable('Angle outside measured/converged table range')
        exact=np.flatnonzero(angles==alpha)
        if len(exact):selected=[rows[int(exact[0])]];weight=0.
        else:
            hi=int(np.searchsorted(angles,alpha));selected=rows[hi-1:hi+1];weight=(alpha-selected[0]['alpha_deg'])/(selected[1]['alpha_deg']-selected[0]['alpha_deg'])
        if any(r['status']!='converged' for r in selected):raise PolarUnavailable('Failed polar point blocks interpolation')
        values=np.array([[r[k] for k in ['cl','cd','cm']] for r in selected])
        return values[0] if len(values)==1 else (1-weight)*values[0]+weight*values[1]
    def lookup(self,alpha_deg,reynolds):
        alpha=finite(alpha_deg,'alpha');re=finite(reynolds,'Re')
        if re<self.reynolds[0] or re>self.reynolds[-1]:raise PolarUnavailable('Reynolds number outside polar coverage')
        exact=np.flatnonzero(self.reynolds==re)
        if len(exact):values=self._alpha(self.documents[int(exact[0])],alpha)
        else:
            hi=int(np.searchsorted(self.reynolds,re));lo=hi-1;weight=np.log(re/self.reynolds[lo])/np.log(self.reynolds[hi]/self.reynolds[lo]);values=(1-weight)*self._alpha(self.documents[lo],alpha)+weight*self._alpha(self.documents[hi],alpha)
        return dict(zip(['cl','cd','cm'],map(float,values)),interpolation='linear alpha / logarithmic Re; no extrapolation',scope='Converged solver data interpolation, not aerodynamic validation')
