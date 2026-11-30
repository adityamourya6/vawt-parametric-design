"""Digitise the red experimental curve of Venkatraman et al. 2023 Figure 27 (raster) using the axes frame and grid lines."""
import json
import sys

import numpy as np
import pymupdf

pix = pymupdf.Pixmap(sys.argv[1])
a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
dark = (r < 80) & (g < 80) & (b < 80)
grey = (abs(r-g) < 12) & (abs(g-b) < 12) & (r > 100) & (r < 220)
# Axes frame: columns/rows with the longest dark runs.
col_dark, row_dark = dark.sum(0), dark.sum(1)
left = int(np.argmax(col_dark[:200])); right = int(np.argmax(col_dark[400:]))+400
bottom = int(np.argmax(row_dark[300:]))+300; top = int(np.argmax(row_dark[:150]))
# Grid lines inside the frame.
inner = grey[top+3:bottom-3, left+3:right-3]
gcols = [c+left+3 for c in np.where(inner.sum(0) > .25*inner.shape[0])[0]]
grows = [rr+top+3 for rr in np.where(inner.sum(1) > .25*inner.shape[1])[0]]
def centres(v):
    out, cur = [], [v[0]]
    for x in v[1:]:
        if x-cur[-1] <= 2: cur.append(x)
        else: out.append(np.mean(cur)); cur = [x]
    out.append(np.mean(cur)); return out
gx, gy = centres(gcols), centres(grows)
print('frame', left, right, top, bottom, 'grid x', gx, 'grid y', gy)
# Calibration: x frame = TSR 0..4 (grid at 1, 2, 3); y frame = Cp 0..0.30 (grid every 0.05).
# Use the left frame (TSR 0) and the three vertical grid lines (TSR 1, 2, 3); the detected right edge is the legend box.
xs = [left]+gx; xv = [0., 1., 2., 3.]
# Horizontal grid lines must be evenly spaced from the bottom frame (Cp 0); keep those within 4 px of k*spacing
# (a line at the legend box is rejected), then fit.
sp = bottom-max(gy)
keep = [(y, round((bottom-y)/sp)*.05) for y in gy if abs((bottom-y)/sp-round((bottom-y)/sp)) < 4/sp]
ys = [bottom]+[y for y, v in keep]; yv = [0.]+[v for y, v in keep]
print('y lines used', keep)
fx, fy = np.polyfit(xs, xv, 1), np.polyfit(ys, yv, 1)
print('x fit residual', np.abs(np.polyval(fx, xs)-xv).max(), 'y fit residual', np.abs(np.polyval(fy, ys)-yv).max())
red = (r > 200) & (g < 90) & (b < 90)
red[:top+110, :] &= False                      # exclude the legend sample line (top band)
cols = np.where(red.any(0))[0]
pts = []
for c in cols:
    rows = np.where(red[:, c])[0]
    pts.append({'tsr': float(np.polyval(fx, c)), 'cp': float(np.polyval(fy, rows.mean())), 'n': int(len(rows))})
json.dump({'frame': [left, right, top, bottom], 'grid_x': gx, 'grid_y': gy, 'points': pts}, open(sys.argv[2], 'w'), indent=1)
print(len(pts), 'columns; tsr range', pts[0]['tsr'], pts[-1]['tsr'])
best = max(pts, key=lambda p: p['cp']); print('peak', best)
for t in (0.5, 0.75, 1.0, 1.25, 1.5, 1.6):
    near = min(pts, key=lambda p: abs(p['tsr']-t)); print(t, round(near['tsr'], 3), round(near['cp'], 4))
