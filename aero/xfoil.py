"""Controlled XFOIL adapter: fresh process per requested point, immutable evidence."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import numpy as np
from aero.geometry import validate_shape
from aero.polars import PolarRequest,cache_key,validate_polar

SOURCE_URL='https://web.mit.edu/drela/Public/web/xfoil/'

def backend_metadata(executable):
    path=Path(executable)
    if not path.is_file():raise FileNotFoundError('XFOIL executable required')
    return {'name':'XFOIL','version':'6.99','executable_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'adapter':'fresh_process_per_alpha_v1','source_url':SOURCE_URL,'license':'GPL; external tool, binary/source package not vendored'}

def coordinate_text(shape_id,points):
    validate_shape(points)
    return 'foil_'+shape_id[:16]+'\n'+''.join(f'{x:.9f} {y:.9f}\n' for x,y in points)

def parse_polar(text):
    rows=[];ready=False
    for line in text.splitlines():
        if 'alpha' in line.lower() and 'CL' in line and 'CD' in line:ready=True;continue
        if not ready:continue
        try:values=[float(v) for v in line.split()]
        except ValueError:continue
        if len(values)>=7 and np.all(np.isfinite(values[:7])):
            rows.append({'alpha_deg':values[0],'cl':values[1],'cd':values[2],'cm':values[4],'transition_top':values[5],'transition_bottom':values[6]})
    return rows

def run_polar(request,coordinates,executable,out,timeout_s=30.,viscous_acceleration=None):
    request.validate()
    if any(abs(a-round(a,3))>1e-10 for a in request.alpha_deg):raise ValueError('XFOIL polar-file resolution requires 0.001-degree requested-angle precision')
    if not np.isfinite(timeout_s) or timeout_s<=0:raise ValueError('Positive timeout required')
    out=Path(out);out.mkdir(parents=True,exist_ok=False);backend=backend_metadata(executable);results=[];artifacts={}
    if viscous_acceleration is not None:
        if not np.isfinite(viscous_acceleration) or not 0<=viscous_acceleration<=1:raise ValueError('Invalid numerical acceleration threshold')
        backend['viscous_acceleration']=float(viscous_acceleration)
    text=coordinate_text(request.shape_id,coordinates)
    for index,alpha in enumerate(request.alpha_deg):
        folder=out/f'point{index:03}';folder.mkdir();(folder/'foil.dat').write_text(text,encoding='ascii')
        commands=f'PLOP\nG\n\nLOAD foil.dat\nPPAR\nN {request.panels}\n\n\nPANE\nPSAV paneled.dat\nOPER\nVISC {request.reynolds:.12g}\nMACH {request.mach:.12g}\nVPAR\nN {request.ncrit:.12g}\nXTR {request.trip_top:.12g} {request.trip_bottom:.12g}\n\nITER {request.iterations}\nPACC\npolar.txt\n\nALFA {alpha:.3f}\nPACC\n\nQUIT\n'
        if viscous_acceleration is not None:
            commands=commands.replace('VPAR\n','VPAR\nVACC '+str(viscous_acceleration)+'\n')
        (folder/'commands.in').write_text(commands,encoding='ascii')
        exit_code=None;timed_out=False;stdout=''
        try:
            process=subprocess.run([str(Path(executable).resolve())],input=commands,cwd=folder,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout_s,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            exit_code=process.returncode;stdout=process.stdout
        except subprocess.TimeoutExpired as error:
            timed_out=True;stdout=error.stdout or '';stdout=stdout.decode(errors='replace') if isinstance(stdout,bytes) else stdout
        (folder/'solver.log').write_text(stdout,encoding='utf-8',errors='replace')
        polar=folder/'polar.txt';parsed=parse_polar(polar.read_text(errors='replace')) if polar.exists() else []
        matching=[r for r in parsed if abs(r['alpha_deg']-alpha)<=.00051]
        version_ok=bool(re.search(r'Version\s+6\.99(?:\s|$)',stdout))
        viscous_ok='rms:' in stdout and 'VISCAL:  Convergence failed' not in stdout
        if len(matching)==1 and exit_code==0 and version_ok and viscous_ok and matching[0]['cd']>=0:
            row={**matching[0],'status':'converged','reason':None}
        else:
            status='timeout' if timed_out else 'backend_error' if exit_code!=0 or not version_ok else 'not_converged'
            row={'alpha_deg':float(alpha),'cl':None,'cd':None,'cm':None,'status':status,'reason':'No uniquely matching converged polar point from a completed, identified XFOIL process'}
        row['exit_code']=exit_code;results.append(row)
        for path in folder.iterdir():
            if path.is_file():artifacts[str(path.relative_to(out)).replace('\\','/')]=hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    count=sum(r['status']=='converged' for r in results)
    result={'schema_version':1,'cache_key':cache_key(request,backend),'request':request.as_dict(),'backend':backend,'samples':results,'converged_count':count,'requested_count':len(results),'complete_solver_polar':count==len(results),'aerodynamic_validated':False,'scope':'Converged static XFOIL points only; no broad-angle, Reynolds/transition sensitivity, panel-independence, dynamic-stall or experimental validity established.','hash_convention':'LF-normalized bytes for point text artifacts; executable uses original binary bytes','artifact_sha256':artifacts}
    validate_polar(result);(out/'polar.json').write_text(json.dumps(result,indent=2,allow_nan=False));return result
