"""Reproduce the existing helical blade from its rational B-spline equations.

Run: python reproduce_blade.py
No SolidWorks session is needed. Lengths and mesh coordinates are millimetres.
"""
from pathlib import Path
import hashlib
import json
import struct
import sys
import numpy as np
from scipy.interpolate import BSpline

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT/'reports/helical_baseline'
DEST = ROOT/'output/mathematical_blade'


class Blade:
    def __init__(self, path):
        self.data = json.loads(Path(path).read_text())

    def grid(self, surface_id, u, v):
        """Evaluate Cartesian product of parameter arrays; output [u,v,xyz]."""
        s = self.data['surfaces'][str(surface_id)]
        if s['source_transform_id'] != 0:
            raise ValueError('This evaluator expects world-coordinate control points')
        w = np.asarray(s['weights'])
        p = np.asarray(s['control_points_mm'])
        bu = BSpline(s['knots_u'], np.eye(w.shape[0]), s['degree_u'])(u)
        bv = BSpline(s['knots_v'], np.eye(w.shape[1]), s['degree_v'])(v)
        denominator = bu @ w @ bv.T
        numerator = np.stack([bu @ (w*p[:,:,i]) @ bv.T for i in range(3)], axis=-1)
        return numerator / denominator[:,:,None]

    def point(self, surface_id, u, v):
        return self.grid(surface_id, [u], [v])[0,0]

    def mesh(self, n=201, nv=201):
        # Native patch domains join into a closed contour; v=0 is the upper end.
        loops=[]
        for sid in [101,63]:
            bounds=self.data['surfaces'][str(sid)]['parameter_bounds']
            loops.append(self.grid(sid,np.linspace(*bounds[:2],n),np.linspace(0,1,nv))[:-1])
        vertices=np.concatenate(loops,axis=0).transpose(1,0,2)
        count=vertices.shape[1]
        faces=[]
        for j in range(nv-1):
            for i in range(count):
                a=j*count+i; an=j*count+(i+1)%count
                b=a+count; bn=an+count
                faces.extend([(a,b,an),(an,b,bn)])
        for row,reverse in [(0,False),(nv-1,True)]:
            cap=triangulate(vertices[row][:,[0,2]])
            for tri in cap:
                t=tuple(row*count+i for i in tri)
                faces.append(t[::-1] if reverse else t)
        vertices=vertices.reshape(-1,3);faces=np.array(faces,dtype=np.int32)
        if signed_volume(vertices,faces)<0:faces=faces[:,::-1]
        return vertices,faces


def cross2(a,b):return a[0]*b[1]-a[1]*b[0]


def triangulate(p):
    """Ear clipping of a simple concave polygon, preserving input winding."""
    area=sum(cross2(a,b) for a,b in zip(p,np.roll(p,-1,axis=0)))
    sign=1 if area>0 else -1
    ids=list(range(len(p)));triangles=[]
    while len(ids)>3:
        found=False
        for k,b in enumerate(ids):
            a=ids[k-1];c=ids[(k+1)%len(ids)]
            if sign*cross2(p[b]-p[a],p[c]-p[b])<=1e-12:continue
            q=p[[i for i in ids if i not in [a,b,c]]]
            tests=[sign*((y[0]-x[0])*(q[:,1]-x[1])-(y[1]-x[1])*(q[:,0]-x[0])) for x,y in [(p[a],p[b]),(p[b],p[c]),(p[c],p[a])]]
            if np.any(np.all(np.array(tests)>=-1e-11,axis=0)):continue
            triangles.append((a,b,c));ids.pop(k);found=True;break
        if not found:raise ValueError('Cap triangulation failed; inspect contour topology')
    triangles.append(tuple(ids))
    return triangles


def signed_volume(v,f):
    t=v[f]
    return float(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6)


def mesh_checks(v,f):
    edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    ordered=np.sort(edges,axis=1)
    _,inverse,counts=np.unique(ordered,axis=0,return_inverse=True,return_counts=True)
    direction=np.where(edges[:,0]<edges[:,1],1,-1)
    balance=np.bincount(inverse,weights=direction)
    t=v[f];a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
    return {'vertices':len(v),'triangles':len(f),'all_edges_have_two_faces':bool(np.all(counts==2)),
            'consistent_edge_orientation':bool(np.all(balance==0)),
            'euler_characteristic':int(len(v)-len(counts)+len(f)),
            'minimum_triangle_area_mm2':float(a.min()),'area_mm2':float(a.sum()),
            'volume_mm3':signed_volume(v,f),'bounds_mm':[v.min(0).tolist(),v.max(0).tolist()],
            'note':'Closed oriented mesh checks do not prove absence of all self-intersections or CAD-kernel solid validity.'}


def write_mesh(v,f,destination=None):
    destination=DEST if destination is None else Path(destination)
    with (destination/'blade.stl').open('wb') as out:
        out.write(b'NURBS blade reproduction; coordinates in mm'.ljust(80,b' '));out.write(struct.pack('<I',len(f)))
        t=v[f];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);normal/=np.linalg.norm(normal,axis=1)[:,None]
        dtype=np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attribute','<u2')])
        records=np.zeros(len(f),dtype=dtype);records['normal']=normal;records['vertices']=t
        out.write(records.tobytes())
    with (destination/'blade.obj').open('w') as out:
        out.write('# Mathematical reproduction of native blade; units mm\n')
        for p in v:out.write('v '+' '.join(f'{x:.12g}' for x in p)+'\n')
        for tri in f:out.write('f '+' '.join(str(x+1) for x in tri)+'\n')


def write_iges(blade,destination=None):
    """Four exact trimmed faces: regenerate side surfaces from JSON equations.

    Native end-cap surfaces and trim curves are retained. Entity IDs 1..137
    form the complete first blade dependency block; no rotor arms are included.
    """
    sys.path.insert(0,str(ROOT/'tools'))
    from analyze_iges_baseline import IGES
    destination=DEST if destination is None else Path(destination)
    source=SOURCE/'rotor_exact.igs';g=IGES(source)
    lines=source.read_text().splitlines()
    directories=[x for x in lines if x[72:73]=='D' and int(x[73:80])<=138]
    original_p={int(x[73:80]):x[:64] for x in lines if x[72:73]=='P'}
    ds=[];ps=[]
    for a,b in zip(directories[::2],directories[1::2]):
        eid=int(a[73:80]);start=int(a[8:16]);count=int(b[24:32])
        raw=''.join(original_p[j] for j in range(start,start+count)).split(';')[0]+';'
        if eid in [63,101]:
            s=blade.data['surfaces'][str(eid)];w=np.array(s['weights']);p=np.array(s['control_points_mm'])
            # Keep IGES property flags and trailing domain/periodicity metadata.
            values=g.e[eid]['values'];nu,nv=w.shape
            prefix=values[:10]
            offset=10+len(s['knots_u'])+len(s['knots_v'])+4*nu*nv
            rebuilt=prefix+s['knots_u']+s['knots_v']+w.T.ravel().tolist()+p.transpose(1,0,2).ravel().tolist()+values[offset:]
            raw=','.join(format(x,'.17g') for x in rebuilt)+';'
        chunks=[raw[i:i+64] for i in range(0,len(raw),64)]
        newstart=len(ps)+1
        a=a[:8]+f'{newstart:8d}'+a[16:]
        b=b[:24]+f'{len(chunks):8d}'+b[32:]
        ds.extend([a,b])
        for chunk in chunks:ps.append(f'{chunk:<64}{eid:8d}P{len(ps)+1:7d}')
    header=[x for x in lines if x[72:73] in ['S','G']]
    ns=sum(x[72:73]=='S' for x in header);ng=len(header)-ns
    terminal=f'S{ns:7d}G{ng:7d}D{len(ds):7d}P{len(ps):7d}'.ljust(72)+'T      1'
    path=destination/'blade_exact.igs';path.write_text('\n'.join(header+ds+ps+[terminal])+'\n')
    reread=IGES(path)
    assert set(reread.e)==set(range(1,138,2))
    assert [k for k,e in reread.e.items() if e['type']==144]==[31,61,99,137]
    return reread


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    data=json.loads((SOURCE/'blade_nurbs_baseline.json').read_text())
    data['surfaces']={k:data['surfaces'][k] for k in ['63','101']}
    data['blade_surface_pairs']=[[63,101]]
    model=DEST/'blade_equations.json';model.write_text(json.dumps(data,indent=2))
    blade=Blade(model);iges=write_iges(blade)
    from analyze_iges_baseline import IGES
    reference=IGES(SOURCE/'source_sketches/rotor_recheck.igs')
    rng=np.random.default_rng(20261102);errors=[];export_errors=[]
    for sid in [63,101]:
        bounds=data['surfaces'][str(sid)]['parameter_bounds']
        for _ in range(100):
            u=rng.uniform(*bounds[:2]);v=rng.uniform(*bounds[2:])
            p=blade.point(sid,u,v)
            errors.append(np.linalg.norm(p-reference.nurbs_surface(sid,u=[u],vv=[v])[0][0,0]))
            export_errors.append(np.linalg.norm(p-iges.nurbs_surface(sid,u=[u],vv=[v])[0][0,0]))
    a=data['surfaces']['101']['parameter_bounds'];b=data['surfaces']['63']['parameter_bounds'];vv=np.linspace(0,1,1001)
    seams=[np.linalg.norm(blade.grid(101,[a[1]],vv)[0]-blade.grid(63,[b[0]],vv)[0],axis=1).max(),
           np.linalg.norm(blade.grid(101,[a[0]],vv)[0]-blade.grid(63,[b[1]],vv)[0],axis=1).max()]
    v0,f0=blade.mesh(101,101);v,f=blade.mesh(201,201)
    coarse=mesh_checks(v0,f0);fine=mesh_checks(v,f)
    write_mesh(v,f)
    delta=abs(fine['volume_mm3']-coarse['volume_mm3'])/fine['volume_mm3']
    result={'units':'mm','scope':'One original blade in rotor-part coordinates; no arms, shaft or other blades',
            'reference_sha256':hashlib.sha256((SOURCE/'source_sketches/rotor_recheck.igs').read_bytes()).hexdigest(),
            'random_surface_points_checked':len(errors),'max_equation_to_fresh_CAD_surface_error_mm':float(max(errors)),
            'max_equation_to_regenerated_IGES_error_mm':float(max(export_errors)),
            'seam_max_gaps_mm':[float(x) for x in seams],
            'coarse_mesh':coarse,'fine_mesh':fine,'relative_volume_change_on_grid_refinement':delta,
            'exact_iges':'Four trimmed analytic/spline faces. Sewing/import as a CAD solid has not been tested.',
            'mesh_accuracy':'Tessellated approximation; refinement comparison is not a global error bound.'}
    passed=max(errors)<1e-8 and max(export_errors)<1e-8 and max(seams)<1e-5 and delta<.001
    passed=passed and fine['all_edges_have_two_faces'] and fine['consistent_edge_orientation'] and fine['euler_characteristic']==2 and fine['minimum_triangle_area_mm2']>0
    result['checks_pass']=bool(passed)
    (DEST/'validation.json').write_text(json.dumps(result,indent=2))
    preview(blade)
    print(json.dumps(result,indent=2))
    if not passed:raise RuntimeError('Blade reproduction failed checks')


def preview(blade,destination=None):
    destination=DEST if destination is None else Path(destination)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig=plt.figure(figsize=(12,7));ax=fig.add_subplot(121,projection='3d');sec=fig.add_subplot(122)
    for sid in [101,63]:
        bounds=blade.data['surfaces'][str(sid)]['parameter_bounds']
        p=blade.grid(sid,np.linspace(*bounds[:2],121),np.linspace(0,1,101))
        ax.plot_surface(p[:,:,0],p[:,:,2],p[:,:,1],color='#287caa',linewidth=0,antialiased=True,alpha=.96)
        for vv,color in zip([0,.5,1],['#c35736','#2f8c65','#7558ac']):
            q=blade.grid(sid,np.linspace(*bounds[:2],501),[vv])[:,0]
            sec.plot(q[:,0],q[:,2],color=color,label=f'v={vv:g}' if sid==101 else None)
    ax.set(xlabel='X (mm)',ylabel='Z (mm)',zlabel='Y / height (mm)',title='Reconstructed blade surface')
    ax.set_box_aspect((250,190,410));ax.view_init(elev=20,azim=-58)
    sec.set(xlabel='X (mm)',ylabel='Z (mm)',title='End and middle parameter sections')
    sec.set_aspect('equal');sec.grid(alpha=.2);sec.legend()
    fig.suptitle('Original helical blade — evaluated from NURBS equations')
    fig.tight_layout();fig.savefig(destination/'blade_preview.png',dpi=170);plt.close(fig)


if __name__=='__main__':main()
