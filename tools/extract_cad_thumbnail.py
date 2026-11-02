import ctypes as c, uuid
from ctypes import wintypes as w
from pathlib import Path
import win32ui, win32gui
from PIL import Image
class GUID(c.Structure):
    _fields_=[('data',c.c_ubyte*16)]
class SIZE(c.Structure):
    _fields_=[('cx',c.c_long),('cy',c.c_long)]
iid=GUID(); iid.data[:]=uuid.UUID('bcc18b79-ba16-442f-80c4-8a59c30c463b').bytes_le
item=c.c_void_p()
c.windll.ole32.CoInitialize(None)
create=c.windll.shell32.SHCreateItemFromParsingName
create.argtypes=[w.LPCWSTR,c.c_void_p,c.POINTER(GUID),c.POINTER(c.c_void_p)]
create.restype=c.c_long
file=r'C:\Projects\vertical axis windmill cad generator\output\verified_assembly\Assem vawt_verified.SLDASM'
hr=create(file,None,c.byref(iid),c.byref(item))
if hr: raise RuntimeError(f'Create item HRESULT {hr}')
vt=c.cast(item,c.POINTER(c.POINTER(c.c_void_p))).contents
get=c.WINFUNCTYPE(c.c_long,c.c_void_p,SIZE,c.c_int,c.POINTER(w.HBITMAP))(vt[3])
bmp=w.HBITMAP(); hr=get(item,SIZE(1024,1024),8,c.byref(bmp))
if hr: raise RuntimeError(f'Thumbnail HRESULT {hr}')
obj=win32ui.CreateBitmapFromHandle(bmp.value)
info=obj.GetInfo(); bits=obj.GetBitmapBits(True)
image=Image.frombuffer('RGB',(info['bmWidth'],info['bmHeight']),bits,'raw','BGRX',0,1)
p=Path(r'C:\Projects\vertical axis windmill cad generator\output\presentations\VAWT_academic_12_ppt169_20261101\images\baseline_cad.png')
image.save(p)
print(image.size,p)
win32gui.DeleteObject(bmp.value)
