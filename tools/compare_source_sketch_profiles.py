"""Read DXF exports of native sketch views; compare curve geometry, not images."""
from pathlib import Path
import numpy as np, json, math
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports'/'helical_baseline'/'source_sketches'
def read_entities(path):
    lines=Path(path).read_text().splitlines();pairs=[(int(lines[i]),lines[i+1].strip()) for i in range(0,len(lines)-1,2)]
    entities=[];active=False;record=None
    for k,v in pairs:
        if k==2 and v=='ENTITIES':active=True;continue
        if active and k==0:
            if record:entities.append(record)
            if v=='ENDSEC':break
            record={'type':v,'pairs':[]}
        elif active and record:record['pairs'].append((k,v))
    return entities
def values(e,k):return [float(v) for key,v in e['pairs'] if key==k]
def points(e,n=3001):
    if e['type']=='ARC':
        cx,cy,r=values(e,10)[0],values(e,20)[0],values(e,40)[0]
        a,b=values(e,50)[0],values(e,51)[0];sweep=(b-a)%360
        ang=np.radians(np.linspace(a,a+sweep,n))
        return np.column_stack([cx+r*np.cos(ang),cy+r*np.sin(ang)])
    if e['type']=='SPLINE':
        cp=np.column_stack([values(e,10),values(e,20)]);kn=values(e,40);degree=int(values(e,71)[0]);w=values(e,41)
        ts=np.linspace(kn[degree],kn[-degree-1],n)
        if w:
            w=np.array(w);p=BSpline(kn,np.column_stack([cp*w[:,None],w]),degree)(ts);return p[:,:2]/p[:,2,None]
        return BSpline(kn,cp,degree)(ts)
    raise ValueError(e['type'])
def profile(path):
    ee=[e for e in read_entities(path) if e['type'] in ['ARC','SPLINE']]
    curves=[points(e) for e in ee];arcs=[e for e in ee if e['type']=='ARC']
    info={'entities':[{'type':e['type'],'radius':values(e,40)[0] if e['type']=='ARC' else None,'arc_sweep_deg':(values(e,51)[0]-values(e,50)[0])%360 if e['type']=='ARC' else None} for e in ee]}
    p=np.concatenate(curves)
    # Shared endpoint between the R100 and R170 arcs is the sharp profile corner.
    aa,bb=[points(e,2) for e in arcs];dist=np.linalg.norm(aa[:,None,:]-bb[None,:,:],axis=2);i,j=np.unravel_index(np.argmin(dist),dist.shape);te=(aa[i]+bb[j])/2
    le=p[np.argmax(np.linalg.norm(p-te,axis=1))];direction=(le-te)/np.linalg.norm(le-te);normal=np.array([-direction[1],direction[0]])
    q=(p-te)@np.stack([direction,normal],axis=1)
    if q[:,1].mean()<0:q[:,1]*=-1
    info['geometric_chord_mm']=float(np.linalg.norm(le-te));info['arc_common_endpoint_gap_mm']=float(dist.min())
    centres=np.array([[values(e,10)[0],values(e,20)[0]] for e in arcs])
    info['arc_centre_spacing_mm']=float(np.linalg.norm(centres[0]-centres[1]))
    return p,q,info
def compare(a,b):
    # Initial rotation and translation from matched arc-sampling correspondence, then geometric ICP.
    aa=a-a.mean(0);bb=b-b.mean(0);u,_,vt=np.linalg.svd(bb.T@aa);rot=u@vt
    if np.linalg.det(rot)<0:u[:,-1]*=-1;rot=u@vt
    fit=bb@rot+a.mean(0)
    tree=cKDTree(a)
    for _ in range(40):
        dist,idx=tree.query(fit);target=a[idx];p=fit-fit.mean(0);q=target-target.mean(0);u,_,vt=np.linalg.svd(p.T@q);r=u@vt
        if np.linalg.det(r)<0:u[:,-1]*=-1;r=u@vt
        updated=p@r+target.mean(0)
        if np.max(np.linalg.norm(updated-fit,axis=1))<1e-10:fit=updated;break
        fit=updated
    d1=tree.query(fit)[0];d2=cKDTree(fit).query(a)[0]
    return {'symmetric_nearest_rms_mm':float(np.sqrt((np.mean(d1*d1)+np.mean(d2*d2))/2)),'symmetric_nearest_max_mm':float(max(d1.max(),d2.max()))}
def main():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    result={};data={};fig,ax=plt.subplots(figsize=(11,5))
    for index,name in enumerate(['Sketch4','Sketch7','Sketch9']):
        if not (OUT/f'{name}.dxf').exists():continue
        p,q,info=profile(OUT/f'{name}.dxf');data[name]=p;result[name]=info
        # Plot separate entities after common chord-frame transform; points kept in entity order.
        for j in range(0,len(q),3001):ax.plot(q[j:j+3001,0],q[j:j+3001,1],color=f'C{index}',label=name if j==0 else None,alpha=.8)
    result['comparisons_to_Sketch4']={name:compare(data['Sketch4'],p) for name,p in data.items() if name!='Sketch4'}
    ax.legend();ax.set_aspect('equal');ax.grid(alpha=.25);ax.set(xlabel='Geometric chord coordinate (mm)',ylabel='Normal coordinate (mm)',title='Direct source sketch outlines in their own planes')
    fig.tight_layout();fig.savefig(OUT/'source_sketch_profile_comparison.png',dpi=160)
    (OUT/'source_sketch_comparison.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
