"""Temporarily reduce out-of-process CAD updates; restore when a worker exits."""
import argparse
import ctypes
import json
from pathlib import Path

import win32com.client as win32


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch-pid', type=int, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if args.report.exists():
        raise FileExistsError('Preserve previous batch-mode evidence')
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = kernel.OpenProcess(0x00100000, False, args.watch_pid)
    if not handle:
        raise OSError(ctypes.get_last_error(), 'Cannot monitor the requested worker')
    app = win32.GetActiveObject('SldWorks.Application')
    previous = bool(app.CommandInProgress)
    report = {'worker_pid': args.watch_pid, 'previous': previous, 'requested': True,
              'scope': 'Documented out-of-process update reduction only. No geometry, limits, sampling counts or acceptance criteria changed.',
              'reference': 'https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISldWorks~CommandInProgress.html'}
    try:
        app.CommandInProgress = True
        report['enabled'] = bool(app.CommandInProgress)
        args.report.write_text(json.dumps(report, indent=2))
        print('CAD batch mode enabled; restoration guard watches worker', args.watch_pid, flush=True)
        while True:
            status = kernel.WaitForSingleObject(handle, 1000)
            if status == 0:
                break
            if status != 258:
                raise OSError('Worker wait failed')
    finally:
        try:
            app.CommandInProgress = previous
            report['restored'] = bool(app.CommandInProgress) == previous
        except Exception as exc:
            report['restored'] = False
            report['restoration_error'] = str(exc)
        args.report.write_text(json.dumps(report, indent=2))
        kernel.CloseHandle(handle)
        print('CAD batch-mode setting restored:', report['restored'], flush=True)


if __name__ == '__main__':
    main()
