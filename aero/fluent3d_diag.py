"""Diagnostics on a finished 3D run (amendment B step 1): blade y+ statistics and per-zone face counts.
Usage: python -m aero.fluent3d_diag <server_folder> <out.json> [case.cas.h5]
If a case is given it is read with its data; otherwise the data already loaded on the server is used.
Changes no settings. Sliding-interface 'non-overlapping' wall zones are reported separately from the blades.
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np

import ansys.fluent.core as pf
from ansys.fluent.core import ScalarFieldDataRequest

warnings.filterwarnings('ignore')


def stats(v):
    return {'faces': int(v.size), 'mean': float(v.mean()), 'p5': float(np.percentile(v, 5)),
            'median': float(np.median(v)), 'p95': float(np.percentile(v, 95)),
            'frac_below_30': float((v < 30).mean()), 'frac_below_5': float((v < 5).mean()),
            'frac_above_300': float((v > 300).mean())}


def main(server, out, case=None):
    s = pf.connect_to_fluent(server_info_file_name=str(Path(server).resolve()/'server_info.txt'))
    if case:
        s.settings.file.read_case_data(file_name=str(Path(case).resolve()))
    walls = list(s.settings.setup.boundary_conditions.wall.keys())
    fd = s.fields.field_data
    per, blade = {}, []
    for z in walls:
        d = fd.get_field_data(ScalarFieldDataRequest(field_name='y-plus', surfaces=[z], node_value=False))
        v = np.asarray(d.get(z, []) if d else [], float)
        per[z] = stats(v) if v.size else {'faces': 0}
        # blade walls carry ':' after '-solid' (main surfaces got a '-non-overlapping' suffix at the sliding
        # conversion; the empty rotor/stator interface walls have no ':' and no faces)
        if ':' in z.rsplit('-solid', 1)[-1] and v.size:
            blade.append(v)
        print(z[-50:], per[z].get('faces'), round(per[z].get('mean', 0), 1), flush=True)
    res = {'blades': stats(np.concatenate(blade)), 'per_zone': per}
    Path(out).write_text(json.dumps(res, indent=1)+'\n')
    print('BLADES', json.dumps(res['blades']), flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:4])
