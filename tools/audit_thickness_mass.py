"""Read maximum-accuracy native mass queries for the open thickness trials."""
import json
from pathlib import Path

import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]


def main():
    target = ROOT/'output/helical_control_trials/step04/mass_accuracy.json'
    if target.exists():
        raise FileExistsError('Preserve the existing mass accuracy audit')
    app = win32.GetActiveObject('SldWorks.Application')
    rows = []
    for run in ['thick04base', 'thick04identity', 'thick04thin', 'thick04thick', 'thick04high']:
        folder = ROOT/'output/native_loft_reconstruction'/run
        model = app.GetOpenDocumentByName(str(folder/'reconstructed_blade.SLDPRT'))
        if model is None:
            raise RuntimeError(f'Model must already be open: {run}')
        status = win32.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        values = model.Extension.GetMassProperties2(2, status, False)
        if values is None or status.value != 0:
            raise RuntimeError(f'Maximum-accuracy mass query failed: {run}, {status.value}')
        prior = json.loads((folder/'validation.json').read_text())['solid']['volume_m3']
        rows.append({'run': run, 'accuracy_setting': 2, 'status': status.value,
            'maximum_accuracy_volume_mm3': values[3]*1e9,
            'prior_body_query_volume_mm3': prior*1e9,
            'difference_from_prior_body_query_mm3': (values[3]-prior)*1e9})
    data = {'rows': rows, 'method': 'IModelDocExtension.GetMassProperties2(Accuracy=2, UseSelected=False), one already validated isolated solid in each part. No model is saved.',
        'scope': 'Numerical integration accuracy audit, not CFD or physical validation. Prior raw body volume queries remain preserved.'}
    target.write_text(json.dumps(data, indent=2))
    print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
