"""Tangency-preserving dependent section law for the experimental surface backend."""
import numpy as np
from scipy.interpolate import BSpline
from helical_sections import align_profiles,compatible_segments
from profile_placement import frame,twist_rate_deg

class SmoothSections:
    def __init__(self,profiles,settings):
        self.references=sorted(align_profiles(profiles),key=lambda p:p['height_fraction'])
        self.families=[compatible_segments([p['segments'][j] for p in self.references]) for j in range(3)]
        self.settings=settings
        if settings['profile_rotation_offset_deg']!=0:
            raise ValueError('Only the approved zero local rotation is supported')

    def homogeneous(self,s):
        if not 0<=s<=1:raise ValueError('Section height outside blade')
        i=0 if s<=.5 else 1;t=2*s-i;b=3*t*t-2*t*t*t
        values=[(1-b)*family[i].c+b*family[i+1].c for family in self.families]
        join=values[2].copy()
        if not np.allclose(join[:,2],1.,atol=1e-14,rtol=0):
            raise ValueError('Joining spline must be polynomial')
        for arc_index,pole,end,neighbour in [(0,1,0,0),(1,-2,-1,-1)]:
            arc=BSpline(self.families[arc_index][0].t,values[arc_index],3)
            h=arc(1.);d=arc.derivative()(1.)
            tangent=(d[:2]*h[2]-h[:2]*d[2])/h[2]**2
            tangent/=np.linalg.norm(tangent)
            old=join[pole,:2]-join[end,:2]
            if old@tangent<0:tangent=-tangent
            join[pole,:2]=join[end,:2]+np.linalg.norm(old)*tangent
        values[2]=join
        return values

    def curve(self,s,j):
        return BSpline(self.families[j][0].t,self.homogeneous(s)[j],3)

    def points(self,s,j,u):
        h=self.curve(s,j)(u);q=h[...,:2]/h[...,2,None]
        anchor,er,et=frame(float(s),self.settings)
        return anchor+q[...,0,None]*er+q[...,1,None]*et

    def normals(self,s,j,u):
        b=self.curve(s,j);h=b(u);dh=b.derivative()(u)
        qu=(dh[...,:2]*h[...,2,None]-h[...,:2]*dh[...,2,None])/h[...,2,None]**2
        _,er,et=frame(float(s),self.settings)
        du=qu[...,0,None]*er+qu[...,1,None]*et
        eps=1e-6;lo=max(0.,s-eps);hi=min(1.,s+eps)
        ds=(self.points(hi,j,u)-self.points(lo,j,u))/(hi-lo)
        n=np.cross(du,ds)
        return n/np.linalg.norm(n,axis=-1)[...,None]

    def profiles(self,count):
        result=[]
        for index,s in enumerate(np.linspace(0.,1.,count)):
            segments=[]
            for j,h in enumerate(self.homogeneous(float(s))):
                segments.append({'type':'bspline','degree':3,'knots':self.families[j][0].t.tolist(),'weights':h[:,2].tolist(),'control_points_mm':(h[:,:2]/h[:,2,None]).tolist()})
            result.append({'name':{0.:'Sketch9',.5:'Sketch7',1.:'Sketch4'}.get(float(s),f'Section{index:02}'),'height_fraction':float(s),'segments':segments})
        return result
