"""Pinned SU2 batch execution and force-history ingestion; no physical promotion."""
import csv
import hashlib
import json
import math
import re
from pathlib import Path
import shutil
import subprocess


def binary_hash(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_history(path):
    with Path(path).open() as stream:
        rows=[{key.strip().strip('"'):float(value) for key,value in row.items()} for row in csv.DictReader(stream,skipinitialspace=True)]
    if any(not math.isfinite(value) for row in rows for value in row.values()):raise ValueError('Nonfinite solver history')
    return rows


def run(executable,config,mesh,destination,iterations=None,timeout_s=120.,threads=1):
    if type(threads) is not int or threads<1:raise ValueError('Positive integer thread count required')
    out=Path(destination);out.mkdir(parents=True,exist_ok=False)
    text=Path(config).read_text()
    if iterations is not None:
        text=re.sub(r'^ITER\s*=.*$',f'ITER= {iterations}',text,flags=re.MULTILINE)
    for key,value in [('HISTORY_OUTPUT','(ITER, RMS_RES, AERO_COEFF)'),('CONV_FILENAME','history')]:
        pattern=rf'^{key}\s*=.*$'
        if re.search(pattern,text,re.MULTILINE):text=re.sub(pattern,f'{key}= {value}',text,flags=re.MULTILINE)
        else:text+=f'\n{key}= {value}\n'
    (out/'case.cfg').write_text(text)
    shutil.copyfile(mesh,out/Path(mesh).name)
    command=[str(Path(executable).resolve()),'case.cfg','-t',str(threads)]
    timed_out=False;exit_code=None
    with (out/'solver.log').open('w') as log:
        try:
            result=subprocess.run(command,cwd=out,stdout=log,stderr=subprocess.STDOUT,
                timeout=timeout_s,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            exit_code=result.returncode
        except subprocess.TimeoutExpired:timed_out=True
    log=(out/'solver.log').read_text(errors='replace')
    rows=read_history(out/'history.csv') if (out/'history.csv').exists() else []
    forces=bool(rows) and all(key in rows[-1] for key in ['CL','CD'])
    version_ok='Release 8.6.0 "Harrier"' in log
    summary={'status':'batch_completed' if exit_code==0 and 'Exit Success (SU2_CFD)' in log and forces and version_ok else 'failed',
        'exit_code':exit_code,'timed_out':timed_out,'force_history_exported':forces,'threads':threads,
        'history_rows':len(rows),'final_history':rows[-1] if rows else None,
        'executable_sha256':binary_hash(executable),'version_banner_verified':version_ok,
        'metrics':None,'aerodynamic_validated':False,'actual_design_eligible':False,
        'scope':'Batch/import/force export evidence only; finite histories do not establish convergence or physical validity',
        'input_sha256':{p.name:binary_hash(p) for p in [out/'case.cfg',out/Path(mesh).name]}}
    (out/'run.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary
