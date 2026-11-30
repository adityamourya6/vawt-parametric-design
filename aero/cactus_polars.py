"""Reader for Sandia CACTUS (Sheldahl & Klimas) multi-Re section files archived in references/aero/sheldahl_cactus."""
import hashlib
import json
from pathlib import Path

import numpy as np

from aero.polars import PolarUnavailable

ROOT = Path('references/aero/sheldahl_cactus')


def verify():
    man = json.loads((ROOT/'manifest.json').read_text())
    for name, e in man['files'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != e['sha256']:
            raise ValueError(f'CACTUS reference hash mismatch: {name}')
    return man['commit']


def read(name):
    """{Re: array[[alpha, cl, cd, cm]]} for e.g. name='NACA_0015'."""
    tables, re, rows = {}, None, []
    for line in (ROOT/f'{name}.dat').read_text().splitlines():
        if line.startswith('Reynolds Number:'):
            if re is not None:
                tables[re] = np.array(rows)
            re, rows = float(line.split(':')[1]), []
        elif re is not None:
            try:
                v = [float(x) for x in line.split()]
            except ValueError:
                continue
            if len(v) == 4:
                rows.append(v)
    tables[re] = np.array(rows)
    return tables


class CactusPolar:
    """Lookup with linear alpha and log-Re interpolation, clamped to the table Re range only on request."""

    def __init__(self, name):
        self.tables = read(name)
        self.re = np.array(sorted(self.tables))

    def lookup(self, alpha_deg, reynolds):
        if not self.re[0] <= reynolds <= self.re[-1]:
            raise PolarUnavailable('Reynolds number outside CACTUS table range')
        vals = {k: [] for k in ('cl', 'cd', 'cm')}
        for r in self.re:
            t = self.tables[r]
            for i, k in enumerate(('cl', 'cd', 'cm')):
                vals[k].append(np.interp(alpha_deg, t[:, 0], t[:, 1+i]))
        x = np.log(self.re)
        return {k: float(np.interp(np.log(reynolds), x, v)) for k, v in vals.items()}


def stall_summary(name, res=(4e4, 8e4, 1.6e5)):
    p = CactusPolar(name)
    out = {}
    for re in res:
        a = np.arange(2., 20.01, .25)
        cl = np.array([p.lookup(x, re)['cl'] for x in a])
        i = next((k for k in range(1, len(cl)-1) if cl[k] >= cl[k-1] and cl[k] > cl[k+1]), int(np.argmax(cl)))
        out[int(re)] = {'stall_deg': float(a[i]), 'clmax': float(cl[i]),
                        'cl_at_15': float(p.lookup(15., re)['cl']), 'cd_at_15': float(p.lookup(15., re)['cd'])}
    return out
