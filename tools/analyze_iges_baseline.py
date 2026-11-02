"""Extract exact IGES entities and evaluate exported CAD curves/surfaces in mm.

Supports the entity types in this rotor's SOLIDWORKS analytic IGES export.
No tessellated STL or fitted substitute is used for the source curves.
"""
from pathlib import Path
import json, re, csv, collections, math
import numpy as np
from scipy.interpolate import BSpline

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports'/'helical_baseline'

class IGES:
    def __init__(self,path):
        lines=Path(path).read_text().splitlines()
        self.global_text=''.join(x[:72] for x in lines if x[72:73]=='G')
        if '2HMM' not in self.global_text:raise ValueError('Expected verified millimetre export')
        ds=[x for x in lines if x[72:73]=='D']; ps={}
        for x in lines:
            if x[72:73]=='P':ps[int(x[73:80])]=x[:64]
        self.e={}
        for a,b in zip(ds[::2],ds[1::2]):
            av=[a[i:i+8].strip() for i in range(0,72,8)];bv=[b[i:i+8].strip() for i in range(0,72,8)]
            eid=int(a[73:80]);start=int(av[1]);count=int(bv[3])
            raw=''.join(ps[j] for j in range(start,start+count)).split(';')[0]
            tokens=raw.replace('D','E').split(',')
            values=[]
            for token in tokens:
                try:values.append(float(token.strip()))
                except ValueError:values.append(token.strip())
            self.e[eid]={'type':int(av[0]),'transform':int(av[6] or 0),'form':int(bv[4] or 0),'status':av[8],'values':values}
    def transform(self,eid,p):
        ref=self.e[eid]['transform'];p=np.asarray(p)
        if ref:
            a=np.asarray(self.e[ref]['values'][1:13]).reshape(3,4)
            p=p@a[:,:3].T+a[:,3]
        return p
    def curve(self,eid,n=301):
        e=self.e[abs(eid)];v=e['values'];t=e['type']
        if t==102:
            p=np.concatenate([self.curve(int(q),n) for q in v[2:2+int(v[1])]])
        elif t==110:p=np.linspace(v[1:4],v[4:7],n)
        elif t==126:
            k,m=map(int,v[1:3]);i=7;kn=np.array(v[i:i+k+m+2]);i+=k+m+2
            w=np.array(v[i:i+k+1]);i+=k+1
            cp=np.array(v[i:i+3*(k+1)]).reshape(-1,3);i+=3*(k+1)
            u=np.linspace(v[i],v[i+1],n)
            b=BSpline(kn,np.eye(k+1),m)(u)
            p=(b@(w[:,None]*cp))/(b@w)[:,None]
        elif t==100:
            z,cx,cy,x0,y0,x1,y1=v[1:8]
            a0=math.atan2(y0-cy,x0-cx);a1=math.atan2(y1-cy,x1-cx)
            sweep=(a1-a0)%(2*math.pi)
            if sweep<1e-10:sweep=2*math.pi
            a=np.linspace(a0,a0+sweep,n);r=math.hypot(x0-cx,y0-cy)
            p=np.column_stack([cx+r*np.cos(a),cy+r*np.sin(a),np.full(n,z)])
        else:raise ValueError(f'Unsupported curve {eid}: {t}')
        return self.transform(abs(eid),p)
    def nurbs_surface(self,eid,u=None,vv=None,n=61):
        e=self.e[eid];v=e['values'];k1,k2,m1,m2=map(int,v[1:5]);i=10
        ku=np.array(v[i:i+k1+m1+2]);i+=k1+m1+2
        kv=np.array(v[i:i+k2+m2+2]);i+=k2+m2+2
        count=(k1+1)*(k2+1);w=np.array(v[i:i+count]).reshape(k2+1,k1+1).T;i+=count
        cp=np.array(v[i:i+3*count]).reshape(k2+1,k1+1,3).transpose(1,0,2);i+=3*count
        bounds=v[i:i+4]
        if u is None:u=np.linspace(bounds[0],bounds[1],n)
        if vv is None:vv=np.linspace(bounds[2],bounds[3],n)
        bu=BSpline(ku,np.eye(k1+1),m1)(u);bv=BSpline(kv,np.eye(k2+1),m2)(vv)
        num=np.einsum('ui,vj,ij,ijc->uvc',bu,bv,w,cp)
        den=np.einsum('ui,vj,ij->uv',bu,bv,w)
        p=num/den[:,:,None]
        return self.transform(eid,p),{'degree_u':m1,'degree_v':m2,'control_shape':[k1+1,k2+1],'bounds':bounds}
    def boundary_curves(self,eid):
        v=self.e[eid]['values']
        if self.e[eid]['type']==144:
            refs=v[4:5+int(v[3])]
            return [int(self.e[int(q)]['values'][4]) for q in refs if q and self.e[int(q)]['type']==142]
        return []
    def revolution(self,eid,n=101):
        e=self.e[eid];v=e['values'];ax=self.curve(int(v[1]),2)
        origin=ax[0];direction=ax[-1]-origin;direction/=np.linalg.norm(direction)
        p=self.curve(int(v[2]),n)-origin
        ang=np.linspace(v[3],v[4],n)
        parallel=(p@direction)[:,None]*direction
        perp=p-parallel;cross=np.cross(direction,p)
        grid=origin+parallel[None,:,:]+np.cos(ang)[:,None,None]*perp[None,:,:]+np.sin(ang)[:,None,None]*cross[None,:,:]
        return self.transform(eid,grid)

def main():
    g=IGES(OUT/'rotor_exact.igs')
    (OUT/'rotor_iges_entities.json').write_text(json.dumps({'units':'mm','global':g.global_text,'entities':g.e},indent=2))
    records=[];curves={};surfaces={}
    for eid,e in g.e.items():
        if e['type']==144:
            refs=g.boundary_curves(eid)
            p=np.concatenate([g.curve(q) for q in refs]) if refs else np.empty((0,3))
            if len(p):
                curves[str(eid)]={'model_curves':refs,'points_mm':p.tolist()}
                records.append({'trimmed_surface':eid,'base_surface':int(e['values'][1]),'base_type':g.e[int(e['values'][1])]['type'],'min_x':p[:,0].min(),'min_y':p[:,1].min(),'min_z':p[:,2].min(),'max_x':p[:,0].max(),'max_y':p[:,1].max(),'max_z':p[:,2].max()})
        if e['type']==128:
            p,meta=g.nurbs_surface(eid)
            surfaces[str(eid)]={'metadata':meta,'sample_bounds_mm':[p.reshape(-1,3).min(0).tolist(),p.reshape(-1,3).max(0).tolist()]}
    (OUT/'rotor_boundary_samples.json').write_text(json.dumps(curves))
    (OUT/'rotor_surface_inventory.json').write_text(json.dumps(surfaces,indent=2))
    with (OUT/'rotor_face_bounds_mm.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    print('Types:',collections.Counter(e['type'] for e in g.e.values()))
    print('Trimmed faces:',len(records))
    print('Long-span B-spline surfaces:')
    for eid,s in surfaces.items():
        if s['sample_bounds_mm'][1][1]-s['sample_bounds_mm'][0][1]>200:print(eid,s)

if __name__=='__main__':main()
