"""Preserve pinned source identities/excerpts for residual and dual-area audit."""
import hashlib
import json
from pathlib import Path
import urllib.request

SOURCES = [
    ('Common/src/geometry/CPhysicalGeometry.cpp', [(6748,6763),(6789,6796),(6831,6865)]),
    ('Common/include/geometry/primal_grid/CPrimalGrid.hpp', [(195,205)]),
    ('Common/src/geometry/dual_grid/CEdge.cpp', [(60,71)]),
    ('SU2_CFD/include/solvers/CScalarSolver.inl', [(493,521)]),
    ('SU2_CFD/include/solvers/CSolver.hpp', [(4456,4485)]),
    ('SU2_CFD/src/solvers/CSolver.cpp', [(2171,2186)]),
    ('SU2_CFD/src/output/CFlowOutput.cpp', [(1292,1297),(1707,1715)]),
    ('SU2_CFD/src/output/CFlowCompOutput.cpp', [(359,370)])]


def audit(root):
    root = Path(root); root.mkdir(parents=True, exist_ok=True)
    records = []
    for path, ranges in SOURCES:
        url = 'https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+path
        raw = urllib.request.urlopen(url).read(); lines = raw.decode().splitlines()
        records.append({'url':url,'sha256':hashlib.sha256(raw).hexdigest(),
                        'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
    (root/'source_audit.json').write_text(json.dumps(records,indent=2)+'\n')
    return records


if __name__=='__main__':
    import sys
    audit(sys.argv[1])
