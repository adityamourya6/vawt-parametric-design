"""Read complete CSV records while SU2 is still writing; never accept a run."""
import csv
import io
import json
import math
from pathlib import Path
from aero.su2_convergence import assess


def snapshot(folder,iteration_offset=0):
    if type(iteration_offset) is not int or iteration_offset<0:raise ValueError('Nonnegative integer offset required')
    path=Path(folder)/'history.csv'
    text=path.read_text() if path.exists() else ''
    partial=bool(text) and not text.endswith('\n')
    if partial:text=text[:text.rfind('\n')+1]
    try:
        rows=[{k.strip().strip('"'):float(v) for k,v in r.items()} for r in csv.DictReader(io.StringIO(text),skipinitialspace=True)]
    except (TypeError,AttributeError,ValueError) as error:
        raise ValueError('Invalid complete live-history record') from error
    if any(not math.isfinite(v) for row in rows for v in row.values()):raise ValueError('Nonfinite complete live-history record')
    last=rows[-1] if rows else None
    assessment=assess(rows)
    return {'complete_records_observed':len(rows),'partial_last_record_omitted':partial,
        'global_last_iteration':None if last is None else last['Inner_Iter']+iteration_offset,
        'last_diagnostic_history':last,'rolling_screen_passed':assessment['steady_history_screen_passed'],
        'mean_window_changes_percent':{k:100*v['max_successive_relative_mean_change'] for k,v in assessment.get('force_checks',{}).items()},
        'force_stationarity_passed':{k:v['passed'] for k,v in assessment.get('force_checks',{}).items()},
        'scope':'Live monitoring only; no successful exit/checkpoint/physical validation implied',
        'aerodynamic_validated':False}


if __name__=='__main__':
    import sys
    print(json.dumps(snapshot(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0),indent=2))
