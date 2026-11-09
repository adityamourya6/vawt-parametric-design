"""Fit the explicit G1 skin as rational tensor-product surfaces, then close a solid."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import make_interp_spline,BSpline
from profile_placement import frame


def world_homogeneous(law,s,j):
    h=law.homogeneous(float(s))[j]
    anchor,er,et=frame(float(s),law.settings)
    return np.column_stack([h[:,2,None]*anchor+h[:,0,None]*er+h[:,1,None]*et,h[:,2]])


def fit_patch(law,j,start,end,tolerance_mm=1e-8):
    probes=np.linspace(start,end,1001)
    expected=np.array([world_homogeneous(law,s,j) for s in probes])
    for count in (17,33,65,129):
        nodes=start+(end-start)*.5*(1-np.cos(np.linspace(0,np.pi,count)))
        samples=np.array([world_homogeneous(law,s,j) for s in nodes])
        fit=make_interp_spline(nodes,samples,k=7)
        actual=fit(probes)
        error=float(np.linalg.norm(actual[...,:3]/actual[...,3,None]-expected[...,:3]/expected[...,3,None],axis=-1).max())
        if error<=tolerance_mm:
            if np.any(fit.c[...,3]<=0):raise ValueError('Fitted weights are not positive')
            return fit,{'segment':j,'height_interval':[start,end],'height_nodes':count,'max_sampled_pole_position_error_mm':error,'target_mm':tolerance_mm,'height_probe_count':len(probes)}
    raise ValueError(f'Surface fit did not converge: {error}')


def array1(values,kind):
    from OCP.collections import Array1_double as TColStd_Array1OfReal,Array1_int as TColStd_Array1OfInteger
    cls=TColStd_Array1OfInteger if kind=='int' else TColStd_Array1OfReal
    a=cls(1,len(values))
    for i,v in enumerate(values):a.SetValue(i+1,int(v) if kind=='int' else float(v))
    return a


def knot_arrays(knots):
    unique,counts=np.unique(knots,return_counts=True)
    return array1(unique,'real'),array1(counts,'int')


def occ_surface(fit,curve_knots):
    from OCP.collections import Array2_gp_Pnt as TColgp_Array2OfPnt
    from OCP.collections import Array2_double as TColStd_Array2OfReal
    from OCP.gp import gp_Pnt
    from OCP.Geom import Geom_BSplineSurface
    h=fit.c;n,m=h.shape[:2]
    poles=TColgp_Array2OfPnt(1,n,1,m);weights=TColStd_Array2OfReal(1,n,1,m)
    for i in range(n):
        for j in range(m):
            poles.SetValue(i+1,j+1,gp_Pnt(*(h[i,j,:3]/h[i,j,3]).tolist()));weights.SetValue(i+1,j+1,float(h[i,j,3]))
    uk,um=knot_arrays(fit.t);vk,vm=knot_arrays(curve_knots)
    return Geom_BSplineSurface(poles,weights,uk,vk,um,vm,fit.k,3,False,False)


def cap(law,s):
    from OCP.collections import Array1_gp_Pnt as TColgp_Array1OfPnt
    from OCP.gp import gp_Pnt
    from OCP.Geom import Geom_BSplineCurve
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
    wire=BRepBuilderAPI_MakeWire()
    for j in (0,2,1):
        h=world_homogeneous(law,s,j);poles=TColgp_Array1OfPnt(1,len(h))
        for i,row in enumerate(h):poles.SetValue(i+1,gp_Pnt(*(row[:3]/row[3]).tolist()))
        knots,mults=knot_arrays(law.families[j][0].t)
        curve=Geom_BSplineCurve(poles,array1(h[:,3],'real'),knots,mults,3,False)
        edge=BRepBuilderAPI_MakeEdge(curve).Edge()
        if j==1:edge.Reverse()
        wire.Add(edge)
    if not wire.IsDone():raise RuntimeError('Cap wire failed')
    face=BRepBuilderAPI_MakeFace(wire.Wire(),True)
    if not face.IsDone():raise RuntimeError('Planar cap failed')
    return face.Face()


def build_solid(law,out):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace,BRepBuilderAPI_Sewing,BRepBuilderAPI_MakeSolid
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.TopoDS import TopoDS
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.BRepLib import BRepLib
    from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
    from OCP.IFSelect import IFSelect_RetDone
    sew=BRepBuilderAPI_Sewing(1e-7,True,True,True,False)
    reports=[];patches=[]
    for lo,hi in [(0.,.5),(.5,1.)]:
        for j in range(3):
            fit,check=fit_patch(law,j,lo,hi)
            surface=occ_surface(fit,law.families[j][0].t)
            face=BRepBuilderAPI_MakeFace(surface,1e-9)
            if not face.IsDone():raise RuntimeError('Surface face construction failed')
            sew.Add(face.Face());reports.append(check)
            patches.append({'height_knots':fit.t.tolist(),'degree_height':fit.k,'profile_knots':law.families[j][0].t.tolist(),'homogeneous_poles_mm':fit.c.tolist()})
    sew.Add(cap(law,0.));sew.Add(cap(law,1.));sew.Perform()
    shape=sew.SewedShape()
    if shape.ShapeType()!=TopAbs_SHELL:raise RuntimeError('Sewing did not yield one shell')
    solid=BRepBuilderAPI_MakeSolid(TopoDS.Shell(shape)).Solid()
    BRepLib.OrientClosedSolid_s(solid)
    if not BRepCheck_Analyzer(solid).IsValid():raise RuntimeError('Constructed solid is invalid')
    writer=STEPControl_Writer();writer.Transfer(solid,STEPControl_AsIs)
    if writer.Write(str(out/'equation_blade.step'))!=IFSelect_RetDone:raise RuntimeError('STEP export failed')
    (out/'surface_definition.json').write_text(json.dumps({'patches':patches,'fit_checks':reports,'ocp_valid_solid':True,'sewing_tolerance_mm':1e-7},indent=2))
    return solid,reports
