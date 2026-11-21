"""Extract Figure 6 marker positions of Cheng et al. 2017 from the PDF vector data and calibrate with the axis tick labels."""
import json
import sys

import pymupdf

doc = pymupdf.open(sys.argv[1])
page = doc[6]
# Axis tick labels: words in the figure region.
words = [w for w in page.get_text('words') if 540 < w[1] < 720 and 150 < w[0] < 520]
num = []
for w in words:
    try:
        num.append((float(w[4]), (w[0]+w[2])/2, (w[1]+w[3])/2))
    except ValueError:
        pass
xt = [(v, x) for v, x, y in num if 636 < y < 643 and x > 220]           # TSR ticks below the axis
yt = [(v, y) for v, x, y in num if x < 220 and y < 634]  # Cp (%) ticks on the left
print('x ticks', xt); print('y ticks', yt)
import numpy as np
ax = np.polyfit([x for v, x in xt], [v for v, x in xt], 1)
ay = np.polyfit([y for v, y in yt], [v for v, y in yt], 1)
# Marker shapes: small closed paths; group by drawing style.
items = []
for d in page.get_drawings():
    r = d['rect']
    if 500 < r.y0 < 636 and 220 < r.x0 < 395 and 1.5 < r.width < 6 and 1.5 < r.height < 6:
        items.append({'cx': (r.x0+r.x1)/2, 'cy': (r.y0+r.y1)/2, 'w': round(r.width, 2), 'h': round(r.height, 2),
                      'fill': d.get('fill'), 'n_items': len(d['items']), 'kinds': ''.join(i[0] for i in d['items'])})
out = []
for it in items:
    it['tsr'] = float(np.polyval(ax, it['cx'])); it['cp_pct'] = float(np.polyval(ay, it['cy']))
    out.append(it)
out.sort(key=lambda i: (i['kinds'], str(i['fill']), i['tsr']))
for o in out:
    print(o['kinds'], o['fill'], o['w'], o['h'], round(o['tsr'], 3), round(o['cp_pct'], 2))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
