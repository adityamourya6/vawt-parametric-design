from pathlib import Path
import win32com.client as win32
p = Path(r'C:\Projects\vertical axis windmill cad generator\output\presentations\VAWT_academic_12_ppt169_20261101')
app=win32.Dispatch('SldWorks.Application')
spec=app.GetOpenDocSpec(r'C:\Projects\vertical axis windmill cad generator\output\verified_assembly\Assem vawt_verified.SLDASM')
spec.Silent=True
spec.ReadOnly=True
model=app.OpenDoc7(spec)
if model is None: raise RuntimeError('CAD could not be opened')
model.ShowNamedView2('*Isometric',7)
model.ViewZoomtofit2()
model.GraphicsRedraw2()
p.joinpath('images').mkdir(exist_ok=True)
result=model.SaveAs3(str(p/'images'/'baseline_cad.png'),0,2)
print('CAD image export result:', result)
print('File exists:', (p/'images'/'baseline_cad.png').exists())
