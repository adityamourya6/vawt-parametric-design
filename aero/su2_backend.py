"""Pinned SU2 batch execution and force-history ingestion; no physical promotion."""
import csv
import hashlib
import json
import math
import re
from pathlib import Path
import shutil
import subprocess
import time


def binary_hash(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_history(path):
    with Path(path).open() as stream:
        rows=[{key.strip().strip('"'):float(value) for key,value in row.items()} for row in csv.DictReader(stream,skipinitialspace=True)]
    if any(not math.isfinite(value) for row in rows for value in row.values()):raise ValueError('Nonfinite solver history')
    return rows


def run(executable,config,mesh,destination,iterations=None,timeout_s=120.,threads=1,
        restart_source=None,iteration_offset=0,history_fields=None,stop_condition=None):
    if stop_condition is not None and not callable(stop_condition):raise ValueError('Callable history stop condition required')
    if type(threads) is not int or threads<1:raise ValueError('Positive integer thread count required')
    if type(iteration_offset) is not int or iteration_offset<0:raise ValueError('Nonnegative integer iteration offset required')
    if iterations is not None and (type(iterations) is not int or iterations<1):raise ValueError('Positive integer iteration cap required')
    if iteration_offset and restart_source is None:raise ValueError('An offset requires a restart input')
    if history_fields is None:history_fields=('ITER','RMS_RES','AERO_COEFF')
    if not isinstance(history_fields,(list,tuple)) or not history_fields or any(
            not isinstance(field,str) or not re.fullmatch(r'[A-Z][A-Z0-9_-]*',field) for field in history_fields):
        raise ValueError('Nonempty history field names required')
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    text=Path(config).read_text()
    if iterations is not None:
        text=re.sub(r'^ITER\s*=.*$',f'ITER= {iterations}',text,flags=re.MULTILINE)
    for key,value in [('HISTORY_OUTPUT','('+', '.join(history_fields)+')'),('CONV_FILENAME','history')]:
        pattern=rf'^{key}\s*=.*$'
        if re.search(pattern,text,re.MULTILINE):text=re.sub(pattern,f'{key}= {value}',text,flags=re.MULTILINE)
        else:text+=f'\n{key}= {value}\n'
    restart_identity=None
    if restart_source is not None:
        # Never let the solver overwrite the archived input with its next output.
        checkpoint=out/'restart_input.dat';shutil.copyfile(restart_source,checkpoint)
        restart_identity={'source':str(Path(restart_source)),'copied_input':'restart_input.dat',
            'sha256':binary_hash(checkpoint),'iteration_offset':iteration_offset,
            'scope':'Steady state restart; pseudo-time/CFL initialization is not assumed bitwise continuous'}
        for key,value in [('RESTART_SOL','YES'),('SOLUTION_FILENAME','restart_input'),('RESTART_FILENAME','restart_flow')]:
            pattern=rf'^{key}\s*=.*$'
            if re.search(pattern,text,re.MULTILINE):text=re.sub(pattern,f'{key}= {value}',text,flags=re.MULTILINE)
            else:text+=f'\n{key}= {value}\n'
    (out/'case.cfg').write_text(text)
    shutil.copyfile(mesh,out/Path(mesh).name)
    command=[str(Path(executable).resolve()),'case.cfg','-t',str(threads)]
    timed_out=False;exit_code=None;stop_reason=None
    with (out/'solver.log').open('w') as log:
        try:
            if stop_condition is None:
                result=subprocess.run(command,cwd=out,stdout=log,stderr=subprocess.STDOUT,
                    timeout=timeout_s,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                exit_code=result.returncode
            else:
                start=time.monotonic()
                with subprocess.Popen(command,cwd=out,stdout=log,stderr=subprocess.STDOUT,
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as process:
                    while True:
                        remaining=timeout_s-(time.monotonic()-start)
                        if remaining<=0:
                            timed_out=True;process.kill();exit_code=process.wait(timeout=10);break
                        try:
                            exit_code=process.wait(timeout=min(2.,remaining));break
                        except subprocess.TimeoutExpired:
                            try:reason=stop_condition(out)
                            except Exception as error:reason='History guard error: '+str(error)
                            if reason:
                                stop_reason=str(reason);process.terminate();exit_code=process.wait(timeout=10);break
        except subprocess.TimeoutExpired:timed_out=True
    log=(out/'solver.log').read_text(errors='replace')
    history_error=None
    try:rows=read_history(out/'history.csv') if (out/'history.csv').exists() else []
    except (ValueError,TypeError,AttributeError) as error:rows=[];history_error=str(error)
    forces=bool(rows) and all(key in rows[-1] for key in ['CL','CD'])
    version_ok='Release 8.6.0 "Harrier"' in log
    summary={'status':'batch_completed' if exit_code==0 and not (timed_out or stop_reason or history_error) and 'Exit Success (SU2_CFD)' in log and forces and version_ok else 'failed',
        'exit_code':exit_code,'timed_out':timed_out,'force_history_exported':forces,'threads':threads,
        'stop_reason':stop_reason,'history_error':history_error,
        'history_rows':len(rows),'final_history':rows[-1] if rows else None,
        'executable_sha256':binary_hash(executable),'version_banner_verified':version_ok,
        'restart':restart_identity,'iteration_offset':iteration_offset,
        'metrics':None,'aerodynamic_validated':False,'actual_design_eligible':False,
        'scope':'Batch/import/force export evidence only; finite histories do not establish convergence or physical validity',
        'input_sha256':{p.name:binary_hash(p) for p in [out/'case.cfg',out/Path(mesh).name]}}
    (out/'run.json').write_text(json.dumps(summary,indent=2)+'\n')
    if restart_identity is not None:
        summary['input_sha256']['restart_input.dat']=restart_identity['sha256']
        (out/'run.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary
