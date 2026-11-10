"""Independent NACA0021 fixture; never a substitute for recovered CAD profiles."""
import hashlib
import json
from pathlib import Path
import numpy as np
from aero.polars import PolarUnavailable


class NACA0021Fixture:
    """Provider-labeled Re270k/2000k tables, bounded interpolation and symmetry.

    Negative alpha uses symmetric-airfoil parity, not additional measurements.
    Missing pitching moment is explicitly omitted in the development solver.
    """
    def __init__(self, root='references/aero/naca0021_nlr311'):
        self.root = Path(root)
        self.manifest = json.loads((self.root/'manifest.json').read_text())
        self.tables = {}
        for re, suffix in [(270000., 'Re_270k'), (2000000., '2000k')]:
            self.tables[re] = {}
            for coefficient in ['cl', 'cd']:
                name = f'{coefficient}_exp_data_{suffix}.txt'
                raw = (self.root/name).read_bytes()
                if hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest() != self.manifest['file_sha256_lf'][name]:
                    raise ValueError('Reference polar hash mismatch')
                table = np.loadtxt(raw.decode().splitlines(), delimiter=',' if re==270000. else None)
                if not np.all(np.isfinite(table)) or np.any(np.diff(table[:,0]) <= 0):
                    raise ValueError('Invalid polar reference table')
                self.tables[re][coefficient] = table
        self.scope = 'Independent symmetric NACA0021 development input, not actual-design or rotor validation; Cm unavailable/omitted'

    def lookup(self, alpha_deg, reynolds):
        if not np.all(np.isfinite([alpha_deg, reynolds])) or not 270000. <= reynolds <= 2000000.:
            raise PolarUnavailable('Benchmark Re outside provider tables')
        alpha = abs(alpha_deg)
        result = {}
        for coefficient in ['cl', 'cd']:
            values = []
            for re in [270000., 2000000.]:
                table = self.tables[re][coefficient]
                if not table[0,0] <= alpha <= table[-1,0]:
                    raise PolarUnavailable('Benchmark alpha outside common source-table coverage')
                values.append(np.interp(alpha, table[:,0], table[:,1]))
            weight = np.log(reynolds/270000.)/np.log(2000000./270000.)
            result[coefficient] = float((1-weight)*values[0]+weight*values[1])
        if alpha_deg < 0: result['cl'] *= -1
        result['scope'] = self.scope
        return result
