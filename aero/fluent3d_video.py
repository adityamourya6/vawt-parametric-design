"""MP4s from the live frames saved by aero/fluent3d_campaign.py (visualisation only).

Frames are frames/<prefix>_<step>.png (one every LIVE_EVERY time steps of 2 degrees) for the prefixes wind, pressure
and vortex. Each frame gets a caption with the revolution and rotor angle. Called with .../wind_movie.mp4 it also
writes pressure_movie.mp4 and vortex_movie.mp4 next to it when those frames exist.
Usage: python -m aero.fluent3d_video <frames_dir> <out.mp4> [fps=15] [steps_per_rev=180]
"""
import re
import sys
from pathlib import Path

import cv2

TITLES = {'wind': 'wind speed', 'wind_top': 'wind speed, top view', 'wind_side': 'wind speed, side view (wind left to right)',
          'wind_iso': 'wind speed, angled view', 'pressure': 'blade pressure', 'vortex': 'vortices (Q-criterion)'}
PREFIXES = ('wind', 'wind_top', 'wind_side', 'wind_iso', 'pressure', 'vortex')


def main(frames, out, fps=15, spr=180, prefix='wind'):
    files = sorted(Path(frames).glob(f'{prefix}_[0-9]*.png'), key=lambda f: int(re.findall(r'\d+', f.stem)[0]))
    if not files:
        raise SystemExit(f'no {prefix} frames in {frames}')
    first = cv2.imread(str(files[0]))
    h, w = first.shape[:2]
    vw = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
    for f in files:
        img = cv2.imread(str(f))
        if img is None:
            continue
        img = cv2.resize(img, (w, h)) if img.shape[:2] != (h, w) else img
        step = int(re.findall(r'\d+', f.stem)[0])
        txt = (f'{TITLES.get(prefix, prefix)}   revolution {step//spr + 1}   rotor angle {(step % spr)*360//spr} deg'
               '   (3D CFD, not validated)')
        cv2.putText(img, txt, (30, h-30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (40, 40, 40), 2, cv2.LINE_AA)
        vw.write(img)
    vw.release()
    print('VIDEO', out, len(files), 'frames', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    extra = list(map(int, a[2:4]))
    if Path(a[1]).name == 'wind_movie.mp4':        # every view whose frames exist gets <prefix>_movie.mp4
        made = 0
        for p in PREFIXES:
            if any(Path(a[0]).glob(f'{p}_[0-9]*.png')):
                main(a[0], Path(a[1]).with_name(f'{p}_movie.mp4'), *extra, prefix=p); made += 1
        if not made:
            raise SystemExit(f'no frames in {a[0]}')
    else:
        main(a[0], a[1], *extra)
