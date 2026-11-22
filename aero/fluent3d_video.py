"""MP4 from the live wind frames saved by aero/fluent3d_campaign.py (visualisation only).

Frames are frames/wind_<step>.png (one every LIVE_EVERY time steps of 2 degrees). Each frame gets a caption with the
revolution and rotor angle. Usage: python -m aero.fluent3d_video <frames_dir> <out.mp4> [fps=15] [steps_per_rev=180]
"""
import re
import sys
from pathlib import Path

import cv2


def main(frames, out, fps=15, spr=180):
    files = sorted(Path(frames).glob('wind_*.png'), key=lambda f: int(re.findall(r'\d+', f.stem)[0]))
    if not files:
        raise SystemExit(f'no frames in {frames}')
    first = cv2.imread(str(files[0]))
    h, w = first.shape[:2]
    vw = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
    for f in files:
        img = cv2.imread(str(f))
        if img is None:
            continue
        img = cv2.resize(img, (w, h)) if img.shape[:2] != (h, w) else img
        step = int(re.findall(r'\d+', f.stem)[0])
        txt = f'revolution {step//spr + 1}   rotor angle {(step % spr)*360//spr} deg   (3D CFD, not validated)'
        cv2.putText(img, txt, (30, h-30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (40, 40, 40), 2, cv2.LINE_AA)
        vw.write(img)
    vw.release()
    print('VIDEO', out, len(files), 'frames', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], *(map(int, a[2:4])))
