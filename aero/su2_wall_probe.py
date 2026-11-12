"""Read SU2 legacy ASCII wall fields from an unconverged checkpoint probe."""
import json
from pathlib import Path
import numpy as np


def read_surface(path):
    tokens=Path(path).read_text().split();i=tokens.index('POINTS');n=int(tokens[i+1])
    points=np.array(list(map(float,tokens[i+3:i+3+3*n]))).reshape(n,3)
    i=tokens.index('POINT_DATA');count=int(tokens[i+1]);i+=2;fields={}
    if count!=n:raise ValueError('Point-data count mismatch')
    while i<len(tokens):
        kind=tokens[i]
        if kind=='SCALARS':
            name=tokens[i+1];components=int(tokens[i+3]);i+=4
            if tokens[i]!='LOOKUP_TABLE':raise ValueError('Missing scalar lookup table')
            i+=2
        elif kind=='VECTORS':name=tokens[i+1];components=3;i+=3
        else:raise ValueError('Unsupported wall-field format')
        values=np.array(list(map(float,tokens[i:i+n*components]))).reshape(n,components);i+=n*components
        if not np.all(np.isfinite(values)):raise ValueError('Nonfinite wall data')
        fields[name]=values[:,0] if components==1 else values
    return points,fields


def analyze(folder):
    folder=Path(folder);points,fields=read_surface(folder/'surface_flow.vtk');yplus=fields['Y_Plus']
    metadata=json.loads((folder/'probe.json').read_text()) if (folder/'probe.json').exists() else {}
    result={'wall_points':len(points),'maximum_y_plus':float(max(yplus)),
        'fraction_y_plus_above_one':float(np.mean(yplus>1)),
        'intermittency_range':[float(min(fields['LM_gamma'])),float(max(fields['LM_gamma']))],
        'scope':metadata.get('scope','Unconverged checkpoint probe; not wall/transition qualification'),
        'converged_wall_resolution_accepted':False,'mass_balance_verified':False}
    (folder/'wall_quality.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    import sys
    print(json.dumps(analyze(sys.argv[1]),indent=2))
