"""One steady update from a completed checkpoint, exporting only the far field."""
import json
from pathlib import Path
import re
from aero.su2_backend import run,read_history,binary_hash
from aero.su2_mass_balance import analyze


def probe(executable,source_folder,destination):
    source=Path(source_folder);out=Path(destination)
    parent_run=json.loads((source/'run.json').read_text())
    if parent_run['status']!='batch_completed':raise ValueError('Completed parent checkpoint required')
    template=out.parent/(out.name+'_input.cfg')
    if template.exists() or out.exists():raise ValueError('Refusing to overwrite probe evidence')
    text=(source/'case.cfg').read_text()
    for key,value in [('OUTPUT_FILES','(SURFACE_PARAVIEW_ASCII)'),('MARKER_PLOTTING','(Farfield)')]:
        text=re.sub(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.MULTILINE)
    template.write_text(text)
    history=read_history(source/('stitched_history.csv' if (source/'stitched_history.csv').exists() else 'history.csv'))
    result=run(executable,template,source/'ogrid_e387.su2',out,iterations=1,threads=1,
        restart_source=source/'restart_flow.dat',iteration_offset=int(history[-1]['Inner_Iter'])+1)
    if result['status']!='batch_completed':return result
    balance=analyze(out)
    balance['source_checkpoint_sha256']=binary_hash(source/'restart_flow.dat')
    balance['extra_steady_updates']=1
    balance['scope']='One auxiliary update from the completed unconverged checkpoint; not part of the main history or physical validation'
    (out/'mass_balance.json').write_text(json.dumps(balance,indent=2)+'\n')
    return balance


if __name__=='__main__':
    import sys
    print(json.dumps(probe(sys.argv[1],sys.argv[2],sys.argv[3]),indent=2))
