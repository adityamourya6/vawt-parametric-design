"""Build docs/parametric_cad_explained.html: the helical-blade CAD law, with figures drawn from the real geometry.

Every number on the page comes from output/parametric_explained/check.json (tools/explain_parametric_check.py)
or is computed here from the production functions. Usage: python tools/build_parametric_explainer.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'tools'))
from helical_thickness import chord_frame, deform_profiles                 # noqa: E402
from profile_placement import extract_profiles, curve, frame, BASELINE      # noqa: E402

CHECK = json.loads((ROOT/'output/parametric_explained/check.json').read_text())
OUT = ROOT/'docs/parametric_cad_explained.html'


def path(pts, sx, sy, ox, oy):
    return 'M'+' L'.join(f'{ox+sx*x:.1f},{oy+sy*y:.1f}' for x, y in pts)


def fig_section():
    """Sketch7 (s = 0.5) in its local frame, baseline and lambda = 1.1, k_t = 1.25, with chord and normal."""
    base = [p for p in extract_profiles()[0] if p['height_fraction'] == .5][0]
    big = [p for p in deform_profiles(extract_profiles()[0], 1.1, 1.25, True) if p['height_fraction'] == .5][0]
    f = chord_frame(base); d = np.array(f['axis']); n = np.array(f['normal']); nose = np.array(f['nose_mm'])
    # rotate the drawing so the chord is horizontal (anchor left, nose right): x' = q.d, y' = q.n
    rot = lambda P: np.column_stack([P@d, P@n])
    allp = np.vstack([rot(curve(s, 200)) for s in big['segments']])
    x0, x1 = -6, allp[:, 0].max()+6; y0, y1 = allp[:, 1].min()-10, allp[:, 1].max()+10
    W = 880; sc = (W-80)/(x1-x0); ox = 40-sc*x0; Hh = sc*(y1-y0)+60; oy = 30+sc*y1
    names = {0: ('R170 arc', 'var(--c1)'), 1: ('R100 arc', 'var(--c2)'), 2: ('joining cubic spline', 'var(--c3)')}
    g = []
    for i, s in enumerate(big['segments']):
        g.append(f'<path d="{path(rot(curve(s, 200)), sc, -sc, ox, oy)}" fill="none" stroke="var(--muted)" stroke-width="1.2" stroke-dasharray="5 4"/>')
    for i, s in enumerate(base['segments']):
        k = 0 if s['type'] == 'arc' and abs(s['radius_mm']-170) < 1e-6 else 1 if s['type'] == 'arc' else 2
        g.append(f'<path d="{path(rot(curve(s, 200)), sc, -sc, ox, oy)}" fill="none" stroke="{names[k][1]}" stroke-width="2.6"/>')
    L = np.linalg.norm(nose)
    g.append(f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ox+sc*L:.1f}" y2="{oy:.1f}" stroke="var(--ink)" stroke-width="1" stroke-dasharray="2 3"/>')
    g.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="5" fill="var(--accent)"/>')
    g.append(f'<circle cx="{ox+sc*L:.1f}" cy="{oy:.1f}" r="4" fill="var(--ink)"/>')
    g.append(f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ox+70:.1f}" y2="{oy:.1f}" stroke="var(--accent)" stroke-width="2.4" marker-end="url(#ah)"/>')
    g.append(f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{ox:.1f}" y2="{oy-70:.1f}" stroke="var(--accent)" stroke-width="2.4" marker-end="url(#ah)"/>')
    t = lambda x, y, s, a='start', cls='lab': g.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" class="{cls}">{s}</text>')
    t(ox+76, oy+5, 'd (chord direction)'); t(ox+8, oy-76, 'n (normal)')
    t(ox-4, oy+22, 'sharp corner = origin, on the guide', 'start', 'lab mono')
    t(ox+sc*L, oy+58, f'farthest point (nose), |q*| = {L:.2f} mm', 'end', 'lab mono')
    leg = [('R170 arc', 'var(--c1)', ''), ('R100 arc', 'var(--c2)', ''), ('joining cubic B-spline', 'var(--c3)', ''),
           ('same section with λ = 1.1, kₜ = 1.25', 'var(--muted)', '5 4')]
    ly = Hh-14; lx = 40
    for name, col, dash in leg:
        g.append(f'<line x1="{lx}" y1="{ly-4}" x2="{lx+28}" y2="{ly-4}" stroke="{col}" stroke-width="2.6" stroke-dasharray="{dash}"/>')
        t(lx+36, ly, name); lx += 36+len(name)*7.4+28
    return (f'<svg viewBox="0 0 {W} {Hh:.0f}" role="img" aria-labelledby="sec-t sec-d"><title id="sec-t">Middle source section</title>'
            f'<desc id="sec-d">The middle reference section drawn to scale in its chord frame, with the deformed version for chord scale 1.1 and thickness multiplier 1.25.</desc>'
            '<defs><marker id="ah" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--accent)"/></marker></defs>'
            + ''.join(g)+'</svg>'), {'chord_px_per_mm': sc}


def fig_top():
    """Top view (X right, Z up) of the three placed baseline sections and the guide circle."""
    prof = sorted(extract_profiles()[0], key=lambda p: p['height_fraction'])
    W = 440; c = W/2; sc = 1.35
    g = [f'<circle cx="{c}" cy="{c}" r="{127.5*sc:.1f}" fill="none" stroke="var(--rule)" stroke-dasharray="3 4"/>',
         f'<circle cx="{c}" cy="{c}" r="3" fill="var(--ink)"/>']
    cols = ['var(--c1)', 'var(--c2)', 'var(--c3)']
    for p, col in zip(prof, cols):
        s = p['height_fraction']; anchor, er, et = frame(s, BASELINE)
        for seg in p['segments']:
            q = curve(seg, 150); P = anchor+q[:, :1]*er+q[:, 1:]*et
            g.append(f'<path d="{path(P[:, [0, 2]], sc, -sc, c, c)}" fill="none" stroke="{col}" stroke-width="2.2"/>')
        ax, az = c+sc*anchor[0], c-sc*anchor[2]
        g.append(f'<line x1="{c}" y1="{c}" x2="{ax:.1f}" y2="{az:.1f}" stroke="{col}" stroke-width="1" stroke-dasharray="2 3"/>')
        g.append(f'<circle cx="{ax:.1f}" cy="{az:.1f}" r="4" fill="var(--accent)"/>')
        th = 75+123*(1-s)
        lx, lz = c+sc*150*np.cos(np.radians(th)), c-sc*150*np.sin(np.radians(th))
        g.append(f'<text x="{lx:.1f}" y="{lz:.1f}" text-anchor="middle" class="lab mono">s={s:g}, θ={th:g}°</text>')
    g.append(f'<line x1="{c}" y1="{c}" x2="{c+60}" y2="{c}" stroke="var(--ink)" marker-end="url(#ah2)"/>')
    g.append(f'<text x="{c+64}" y="{c+4}" class="lab mono">+X</text>')
    g.append(f'<line x1="{c}" y1="{c}" x2="{c}" y2="{c-60}" stroke="var(--ink)" marker-end="url(#ah2)"/>')
    g.append(f'<text x="{c+6}" y="{c-62}" class="lab mono">+Z</text>')
    return (f'<svg viewBox="0 0 {W} {W}" role="img" aria-labelledby="top-t top-d"><title id="top-t">Sections seen from above</title>'
            f'<desc id="top-d">Top view of the three baseline sections placed on the 127.5 mm guide circle at 198, 136.5 and 75 degrees.</desc>'
            '<defs><marker id="ah2" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--ink)"/></marker></defs>'
            + ''.join(g)+'</svg>')


def fig_twist():
    """theta(s) for a = -0.4, 0, 0.4 at Phi = 123 (left) and the smoothstep blend b(t) (right)."""
    W, Hh = 440, 300; x0, y0, w, h = 54, 20, 360, 230
    g = []
    for k, v in enumerate(range(75, 199+1, 25)):
        y = y0+h-(v-75)/(198-75)*h
        g.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0+w}" y2="{y:.1f}" stroke="var(--rule)"/><text x="{x0-6}" y="{y+4:.1f}" text-anchor="end" class="tick">{v}°</text>')
    for s in (0, .25, .5, .75, 1):
        g.append(f'<text x="{x0+w*s:.1f}" y="{y0+h+18}" text-anchor="middle" class="tick">{s:g}</text>')
    g.append(f'<text x="{x0+w/2}" y="{Hh-4}" text-anchor="middle" class="tick">height fraction s = Y / H</text>')
    for a, col, lab in ((-.4, 'var(--c2)', 'a = −0.4'), (0., 'var(--ink)', 'a = 0'), (.4, 'var(--c1)', 'a = +0.4')):
        s = np.linspace(0, 1, 101); th = 75+123*(1-s-a*s*(1-s))
        P = np.column_stack([x0+w*s, y0+h-(th-75)/(198-75)*h])
        g.append(f'<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x, y in P)+f'" fill="none" stroke="{col}" stroke-width="2.2"/>')
        i = 30
        g.append(f'<text x="{P[i,0]+(8 if a>0 else -8 if a<0 else 6):.1f}" y="{P[i,1]+(14 if a>0 else -8 if a<0 else -6):.1f}" text-anchor="{"start" if a>=0 else "end"}" class="lab" fill="{col}">{lab}</text>')
    left = (f'<svg viewBox="0 0 {W} {Hh}" role="img" aria-labelledby="tw-t tw-d"><title id="tw-t">Twist law</title>'
            '<desc id="tw-d">Guide angle against height for twist distribution minus 0.4, 0 and plus 0.4 at 123 degrees total twist; all three share both end angles.</desc>'
            + ''.join(g)+'</svg>')
    g = []
    for v in (0, .5, 1):
        y = y0+h-v*h
        g.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0+w}" y2="{y:.1f}" stroke="var(--rule)"/><text x="{x0-6}" y="{y+4:.1f}" text-anchor="end" class="tick">{v:g}</text>')
    for s in (0, .25, .5, .75, 1):
        g.append(f'<text x="{x0+w*s:.1f}" y="{y0+h+18}" text-anchor="middle" class="tick">{s:g}</text>')
    g.append(f'<text x="{x0+w/2}" y="{Hh-4}" text-anchor="middle" class="tick">s (sections Sketch9 → Sketch7 → Sketch4)</text>')
    s = np.linspace(0, 1, 201); t = np.where(s <= .5, 2*s, 2*s-1); b = 3*t*t-2*t**3
    wgt = np.where(s <= .5, b, 1+b)/2      # 0 at Sketch9, 0.5 at Sketch7, 1 at Sketch4
    P = np.column_stack([x0+w*s, y0+h-wgt*h])
    g.append(f'<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x, y in P)+'" fill="none" stroke="var(--accent)" stroke-width="2.4"/>')
    g.append(f'<path d="M{x0},{y0+h} L{x0+w},{y0}" stroke="var(--muted)" stroke-dasharray="5 4" fill="none"/>')
    g.append(f'<text x="{x0+w*.62:.1f}" y="{y0+h*.52:.1f}" class="lab" fill="var(--muted)">straight-line blend</text>')
    g.append(f'<text x="{x0+w*.2:.1f}" y="{y0+h*.95:.1f}" class="lab" fill="var(--accent)">smoothstep used</text>')
    right = (f'<svg viewBox="0 0 {W} {Hh}" role="img" aria-labelledby="ss-t ss-d"><title id="ss-t">Section blend weight</title>'
             '<desc id="ss-d">Position between the three source sections against height: the smoothstep blend is flat at each source section, the straight-line blend is not.</desc>'
             + ''.join(g)+'</svg>')
    return left, right


def main():
    sec_svg, _ = fig_section(); top_svg = fig_top(); tw_svg, ss_svg = fig_twist()
    bs = CHECK['baseline_sections']; mv = CHECK['matrix_vs_code']
    rows = ''.join(f"<tr><td>{b['name']}</td><td class=num>{b['s']:g}</td><td class=num>{410*b['s']:g}</td>"
                   f"<td class=num>{abs(b['segments'][0][2]):.2f}° / {abs(b['segments'][1][2]):.2f}°</td><td class=num>{b['segments'][2][3]}</td>"
                   f"<td class=num>{b['chord_extent_mm']:.3f}</td><td class=num>{b['max_thickness_mm']:.3f}</td><td class=num>{b['t_over_c']:.4f}</td></tr>" for b in bs)
    chk = ''.join(f"<tr><td>{k.replace('_', ' ')}</td><td class=num>{v['max_point_difference_mm']:.1e}</td>"
                  f"<td class=num>{v['anchor_on_guide_max_error_mm']:.1e}</td><td class=num>{v['max_effect_of_tangency_repair_mm']:.3f}</td></tr>" for k, v in mv.items())
    html = TEMPLATE.replace('{{SEC}}', sec_svg).replace('{{TOP}}', top_svg).replace('{{TW}}', tw_svg).replace('{{SS}}', ss_svg)
    html = html.replace('{{ROWS}}', rows).replace('{{CHK}}', chk)
    OUT.parent.mkdir(exist_ok=True); OUT.write_text(html, encoding='utf-8')
    print(OUT, len(html))


TEMPLATE = (ROOT/'tools/parametric_explainer_template.html').read_text(encoding='utf-8') if (ROOT/'tools/parametric_explainer_template.html').exists() else ''

if __name__ == '__main__':
    main()
