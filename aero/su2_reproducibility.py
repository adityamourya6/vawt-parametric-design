"""Matched steady E387 repeat and split-restart investigation, not polar validation."""
import argparse
import json
import re
import struct
from pathlib import Path

import numpy as np

from aero.su2_backend import binary_hash, read_history, run

SOURCE = Path('output/su2_continuation/20261112/sst_lm_block4')
EXECUTABLE = Path.home() / 'AppData/Local/vawt-tools/SU2-8.6.0/bin/SU2_CFD.exe'
EXPECTED_BINARY = '01f22d0c9de2e9a5feea666f67adf3957f503d2e14ca6fd998a9a28a11417bf7'


def restart_fields(path):
    """Read the known little-endian SU2 binary header and point-major doubles.

    Refuse other layouts. Trailing iteration metadata is excluded from fields.
    """
    b = Path(path).read_bytes()
    magic, fields, points, precision, _ = struct.unpack('<5i', b[:20])
    if magic != 535532 or fields != 10 or points != 147496 or precision not in (0, 8):
        raise ValueError('Unexpected E387 binary restart layout')
    names = [b[20+33*i:20+33*(i+1)].split(b'\0')[0].decode() for i in range(fields)]
    offset = 20 + 33*fields
    data = np.frombuffer(b, dtype='<f8', count=points*fields, offset=offset).reshape(points, fields)
    if not np.all(np.isfinite(data)):
        raise ValueError('Nonfinite restart fields')
    return names, data


def compare(left, right):
    a, b = read_history(left/'history.csv'), read_history(right/'history.csv')
    a = a[-len(b):]
    if len(a) != len(b):
        raise ValueError('Mismatched aligned history lengths')
    force = {k: max(abs(x[k]-y[k]) for x, y in zip(a, b)) for k in ('CL', 'CD', 'CMz')}
    residual = {k: max(abs(x[k]-y[k]) for x, y in zip(a, b))
                for k in a[0] if k.startswith('rms[')}
    names, x = restart_fields(left/'restart_flow.dat')
    other, y = restart_fields(right/'restart_flow.dat')
    if names != other:
        raise ValueError('Restart field identities differ')
    field = {k: {'max_abs': float(np.max(np.abs(x[:, i]-y[:, i]))),
                 'relative_l2': float(np.linalg.norm(x[:, i]-y[:, i]) / max(np.linalg.norm(x[:, i]), 1e-30))}
             for i, k in enumerate(names)}
    return {'aligned_rows': len(b), 'force_max_abs': force,
            'residual_max_abs_log10': residual, 'restart_field_errors': field,
            'within_declared_tolerance': bool(max(force.values()) <= 1e-10 and
                max(residual.values()) <= 1e-6 and max(v['relative_l2'] for v in field.values()) <= 1e-9)}


def campaign(destination):
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=False)
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY:
        raise ValueError('Solver executable identity differs')
    source_hash = binary_hash(SOURCE/'restart_flow.dat')
    text = (SOURCE/'case.cfg').read_text()
    for key, value in [('CFL_ADAPT', 'NO'), ('CFL_NUMBER', '1'),
                       ('OUTPUT_WRT_FREQ', '20'), ('SCREEN_WRT_FREQ_INNER', '1')]:
        text, n = re.subn(rf'^{key}\s*=.*$', f'{key}= {value}', text, flags=re.MULTILINE)
        if n != 1:
            raise ValueError(f'Expected one {key}')
    config = out/'input.cfg'
    config.write_text(text)
    spec = {'source_checkpoint_sha256': source_hash, 'executable_sha256': EXPECTED_BINARY,
            'mesh_sha256': binary_hash(SOURCE/'ogrid_e387.su2'), 'fixed_cfl': 1,
            'threads': 1, 'full_updates': 40, 'split_updates': [20, 20],
            'history_alignment': 'full local rows 20..39 versus split second-leg rows 0..19',
            'tolerances': {'force_absolute': 1e-10, 'residual_log10_absolute': 1e-6,
                           'restart_field_relative_l2': 1e-9},
            'tolerance_scope': 'Strict numerical reproducibility screen, not aerodynamic error bounds'}
    (out/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    for label, count, restart, offset in [
        ('continuous', 40, SOURCE/'restart_flow.dat', 5004),
        ('repeat', 40, SOURCE/'restart_flow.dat', 5004),
        ('split_first', 20, SOURCE/'restart_flow.dat', 5004),
        ('split_second', 20, out/'split_first/restart_flow.dat', 5024),
    ]:
        print(f'Running {label}: {count} updates', flush=True)
        result = run(EXECUTABLE, config, SOURCE/'ogrid_e387.su2', out/label,
                     iterations=count, timeout_s=180, threads=1,
                     restart_source=restart, iteration_offset=offset)
        if result['status'] != 'batch_completed' or result['history_rows'] != count:
            raise RuntimeError(f'{label} did not complete exactly {count} updates')
    if binary_hash(SOURCE/'restart_flow.dat') != source_hash:
        raise RuntimeError('Source restart changed')
    report = {'repeat': compare(out/'continuous', out/'repeat'),
              'split_restart': compare(out/'continuous', out/'split_second'),
              'source_preserved': True, 'aerodynamic_validated': False,
              'scope': 'One checkpoint, fixed CFL 1, 40 updates, serial execution only'}
    report['input_restart_field_names'] = restart_fields(SOURCE/'restart_flow.dat')[0]
    (out/'comparison.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2), flush=True)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('destination')
    campaign(parser.parse_args().destination)
