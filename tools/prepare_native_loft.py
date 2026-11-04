"""Emit a fresh-part SolidWorks macro from recovered mathematical inputs.

This creates new sketches and a guided solid loft; it never copies the source
solid or its surface poles. Run the emitted SWB inside SolidWorks.
"""
import argparse
import json
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from profile_placement import extract_profiles,curve,place,BASELINE


def num(x):
    return format(float(x),'.17g').replace('e','E')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',default='run01')
    parser.add_argument('--flip-planes',action='store_true')
    args=parser.parse_args()
    if not args.run.isalnum(): raise ValueError('Run name must be alphanumeric')
    out=ROOT/'output/native_loft_reconstruction'/args.run
    out.mkdir(parents=True,exist_ok=True)
    macro=out/'build_native_loft.swb'
    if macro.exists(): raise FileExistsError('Use a new run name to preserve previous attempts')
    profiles,_=extract_profiles()
    lines=['Sub main()', 'On Error GoTo Failed',
           'Dim app As Object, doc As Object, sm As Object, sk As Object, ft As Object',
           'Dim seg As Object, sd As Object, math As Object, mp As Object, tr As Object',
           'Dim loft As Object, ld As Object, fault As Object, bd As Object',
           'Dim vals As Variant, created As Variant, bodies As Variant, props As Variant',
           'Dim cp() As Double, knots() As Double, pts(8) As Double, pointData(2) As Double',
           'Dim i As Long, j As Long, f As Integer, errors As Long, warnings As Long',
           'Dim ok As Boolean, coords As Variant, chains(2) As Variant, chain(2) As Object',
           'Dim stage As String',
           'Set app = Application.SldWorks',
           f'Open "{out / "build.log"}" For Output As #1', 'f = 1',
           r'Set doc = app.NewDocument("C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\Part.PRTDOT", 0, 0, 0)',
           'If doc Is Nothing Then Err.Raise 1001, , "New part failed"',
           'Set sm = doc.SketchManager', 'Set math = app.GetMathUtility',
           'Print #f, "NEW_PART|" & doc.GetTitle']
    def add(s): lines.append(s)
    # Independent datum planes instead of shaft face dependencies.
    for h,name in [(205,'MidDatum'),(410,'TopDatum')]:
        add('doc.ClearSelection2 True')
        add('ok = doc.Extension.SelectByID2("Top Plane", "PLANE", 0, 0, 0, False, 0, Nothing, 0)')
        add(f'Set ft = doc.FeatureManager.InsertRefPlane({264 if args.flip_planes else 8}, {h/1000}, 0, 0, 0, 0)')
        add('If ft Is Nothing Then Err.Raise 1002, , "Datum plane failed"')
        add(f'ft.Name = "{name}"')
    inputs=[]
    for p in reversed(profiles):
        s=p['height_fraction'];name=p['name'];plane={0:'Top Plane',.5:'MidDatum',1:'TopDatum'}[s]
        add('doc.ClearSelection2 True')
        add(f'ok = doc.Extension.SelectByID2("{plane}", "PLANE", 0, 0, 0, False, 0, Nothing, 0)')
        add('If Not ok Then Err.Raise 1003, , "Profile plane selection failed"')
        add('sm.InsertSketch True');add('Set sk = sm.ActiveSketch');add('Set tr = sk.ModelToSketchTransform')
        add('vals = tr.ArrayData')
        add('For i = 0 To 15: Print #f, "TRANSFORM|" & Str(i) & "|" & Str(vals(i)): Next i')
        add(f'Set mp = math.CreatePoint(Array(0#, {num(410*s/1000)}, 0#))')
        add('Set mp = mp.MultiplyTransform(tr)');add('vals = mp.ArrayData')
        add(f'Print #f, "PLANE_RESIDUAL|{name}|" & Str(vals(2))')
        add('If Abs(vals(2)) > 0.00000001 Then Err.Raise 1004, , "Datum plane sign mismatch"')
        add('sm.AddToDB = True')
        for arc in [a for a in p['segments'] if a['type']=='arc']:
            world=place(curve(arc,3),s,BASELINE)/1000
            # API arguments are start, end, intermediate point.
            for i,point in enumerate(world[[0,2,1]]):
                add('Set mp = math.CreatePoint(Array('+', '.join(num(x) for x in point)+'))')
                add('Set mp = mp.MultiplyTransform(tr)');add('vals = mp.ArrayData')
                for j in range(3):add(f'pts({i*3+j}) = vals({j})')
            add('Set seg = sm.Create3PointArc(pts(0),pts(1),pts(2),pts(3),pts(4),pts(5),pts(6),pts(7),pts(8))')
            add('If seg Is Nothing Then Err.Raise 1005, , "Arc creation failed"')
        sp=next(a for a in p['segments'] if a['type']=='bspline')
        world=place(sp['control_points_mm'],s,BASELINE)/1000
        add(f'ReDim cp({world.size-1})')
        for i,point in enumerate(world):
            add('Set mp = math.CreatePoint(Array('+', '.join(num(x) for x in point)+'))')
            add('Set mp = mp.MultiplyTransform(tr)');add('vals = mp.ArrayData')
            for j in range(3):add(f'cp({i*3+j}) = vals({j})')
        add(f'ReDim knots({len(sp["knots"])-1})')
        for i,x in enumerate(sp['knots']):add(f'knots({i}) = {num(x)}')
        add(f'stage = "{name}|CreateSplineParamData"')
        add('Print #f, "BEGIN|" & stage')
        add('Set sd = sm.CreateSplineParamData')
        for prop,val in [('Dimension',3),('Order',4),('ControlPointsCount',len(world))]:
            add(f'stage = "{name}|Set{prop}"')
            add('Print #f, "BEGIN|" & stage')
            add(f'sd.{prop} = {val}')
            add('Print #f, "OK|" & stage')
        add('sd.Periodic = False');add('coords = cp');add('ok = sd.SetControlPoints(coords)');add('If Not ok Then Err.Raise 1006, , "Spline control data rejected"')
        add('coords = knots');add('ok = sd.SetKnotPoints(coords)');add('If Not ok Then Err.Raise 1007, , "Spline knot data rejected"')
        add('created = sm.CreateSplinesByEqnParams2(sd)');add('If Not IsArray(created) Then Err.Raise 1008, , "Spline creation failed"')
        add('sm.AddToDB = False');add('Set ft = sk.GetFeature');add(f'ft.Name = "Profile_{name}"')
        add('sm.InsertSketch True');add(f'Print #f, "PROFILE_CREATED|{name}"')
        inputs.append({'source':name,'height_mm':410*s,'segments':p['segments']})
    # Circle on upper datum. Its sketch normal points down the rotor axis.
    add('doc.ClearSelection2 True')
    add('ok = doc.Extension.SelectByID2("TopDatum", "PLANE", 0, 0, 0, False, 0, Nothing, 0)')
    add('sm.InsertSketch True');add('Set sk = sm.ActiveSketch')
    add('Set seg = sm.CreateCircleByRadius(0, 0, 0, 0.1275)')
    add('Set ft = sk.GetFeature');add('ft.Name = "GuideCircle"');add('sm.InsertSketch True')
    add('doc.ClearSelection2 True')
    add('ok = doc.Extension.SelectByID2("GuideCircle", "SKETCH", 0, 0, 0, False, 0, Nothing, 0)')
    add(f'doc.InsertHelix False, True, False, False, 2, 0.41, 1.2, {num(410/1200)}, 0, {num(np.radians(285))}')
    add('Set ft = doc.FeatureByName("Helix/Spiral1")')
    add('If ft Is Nothing Then Err.Raise 1009, , "Helix creation failed"')
    add('Print #f, "HELIX_CREATED"');add('doc.ClearSelection2 True')
    for p in reversed(profiles):
        a=BASELINE['guide_radius_mm']*np.array([np.cos(np.radians(75+123*(1-p['height_fraction']))),np.sin(np.radians(75+123*(1-p['height_fraction'])))])/1000
        add(f'ok = doc.Extension.SelectByID2("Profile_{p["name"]}", "SKETCH", {num(a[0])}, {num(.410*p["height_fraction"])}, {num(a[1])}, True, 1, Nothing, 0)')
        add('If Not ok Then Err.Raise 1010, , "Loft profile selection failed"')
    add('ok = doc.Extension.SelectByID2("Helix/Spiral1", "REFERENCECURVES", 0, 0, 0, True, 2, Nothing, 0)')
    add('If Not ok Then Err.Raise 1011, , "Guide selection failed"')
    add('Set loft = doc.FeatureManager.InsertProtrusionBlend2(False, True, False, 1, 0, 0, 1, 1, True, True, False, 0, 0, 0, False, False, True, 0)')
    add('If loft Is Nothing Then Err.Raise 1012, , "Guided solid loft failed"')
    add('loft.Name = "ReconstructedBlade"');add('Set ld = loft.GetDefinition')
    add('coords = ld.PickPoints')
    summary=json.loads((ROOT/'reports/helical_baseline/native_anomaly_summary.json').read_text())
    for c in summary['native_loft_connectors']:
        add(f'created = coords({c["chain_index"]})')
        for j,xyz in enumerate(c['world_points_mm']):
            add(f'Set mp = created({j})');add('vals = mp.ArrayData')
            add(f'Print #f, "CONNECTOR|{c["chain_index"]}|{j}|" & Str(vals(0)) & "|" & Str(vals(1)) & "|" & Str(vals(2))')
            for k,x in enumerate(xyz):add(f'If Abs(vals({k}) - ({num(x/1000)})) > 0.00000001 Then Err.Raise 1013, , "Loft connector differs from native reference"')
    add('ok = doc.ForceRebuild3(False)');add('Print #f, "REBUILD|" & Str(ok)')
    add('bodies = doc.GetBodies2(0, False)')
    add('If Not IsArray(bodies) Then Err.Raise 1014, , "No solid body"')
    add('Print #f, "BODY_COUNT|" & Str(UBound(bodies)+1)')
    add('If UBound(bodies) <> 0 Then Err.Raise 1015, , "Expected one blade solid"')
    add('Set bd = bodies(0)');add('Set fault = bd.Check3');add('Print #f, "FAULT_COUNT|" & Str(fault.Count)')
    add('If fault.Count <> 0 Then Err.Raise 1016, , "Body faults reported"')
    add('props = bd.GetMassProperties(1)');add('Print #f, "VOLUME_M3|" & Str(props(3))')
    add('doc.ClearSelection2 True');add('doc.ViewZoomtofit2')
    for ext in ['SLDPRT','igs']:
        add(f'ok = doc.Extension.SaveAs("{out / ("reconstructed_blade."+ext)}", 0, 1, Nothing, errors, warnings)')
        add(f'Print #f, "SAVE_{ext}|" & Str(ok) & "|" & Str(errors) & "|" & Str(warnings)')
        add('If Not ok Then Err.Raise 1017, , "Save/export failed"')
    add('Print #f, "DONE"');add('Close #f');add('MsgBox "Separate native blade reconstructed; comparison still required."');add('Exit Sub')
    add('Failed:');add('Print #1, "FAILED|" & Str(Err.Number) & "|" & Err.Description');add('Close #1');add('MsgBox "Reconstruction stopped: " & Err.Description');add('End Sub')
    # MathUtility silently interprets Variant-element arrays incorrectly in SWB.
    # Its points must receive a typed Double SAFEARRAY.
    expanded=[]
    for line in lines:
        if 'math.CreatePoint(Array(' in line:
            lhs,values=line.split('math.CreatePoint(Array(',1)
            xyz=values[:-2].split(',')
            assert len(xyz)==3
            expanded.extend(f'pointData({i}) = {v.strip()}' for i,v in enumerate(xyz))
            # Use the documented transform array directly. This avoids the
            # legacy SWB MathUtility array-marshalling path entirely.
            expanded.append('vals = tr.ArrayData')
            expanded.append('coords = Array(0#, 0#, 0#)')
            for i in range(3):
                expanded.append(f'coords({i}) = pointData(0)*vals({i}) + pointData(1)*vals({i+3}) + pointData(2)*vals({i+6}) + vals({i+9})')
        elif line=='Set mp = mp.MultiplyTransform(tr)':
            continue
        elif line=='vals = mp.ArrayData' and expanded and expanded[-1].startswith('coords(2) = pointData'):
            expanded.append('vals = coords')
        else: expanded.append(line)
    # Record the last attempted spline operation even if SWB rejects a setter.
    instrumented=[]
    for line in expanded:
        for token,label in [('sd.Periodic =', 'SetPeriodic'), ('ok = sd.SetControlPoints', 'SetControlPoints'), ('ok = sd.SetKnotPoints', 'SetKnotPoints'), ('created = sm.CreateSplinesByEqnParams2', 'CreateSplinesByEqnParams2')]:
            if line.startswith(token):
                instrumented.extend([f'stage = "{label}"', 'Print #f, "BEGIN|" & stage'])
                break
        if line.startswith('Print #1, "FAILED|"'):
            line += ' & "|STAGE|" & stage'
        instrumented.append(line)
    macro.write_text('\r\n'.join(instrumented)+'\r\n',encoding='ascii')
    (out/'inputs.json').write_text(json.dumps({'settings':BASELINE,'profile_inputs':inputs,'loft_connectors':summary['native_loft_connectors'],'scope':'Fresh sketches and guided native loft; no source solid/surface copied'},indent=2))
    print(macro)


if __name__=='__main__':main()
