> Interpretation update (2 November 2026): These measurements describe cuts through the finished loft. They do not establish intentional variation of the input airfoil sketches. Direct sketch comparison and fresh-export verification are recorded in [SOURCE_PROFILE_VERIFICATION.md](source_sketches/SOURCE_PROFILE_VERIFICATION.md). Do not use the fitted thickness curve as a parametric design law.

# Thickness and rate of change every 5% of blade height

Measurements come from the native CAD spline surfaces. One step is 20.5 mm of axial reference height (5% of 410 mm). These describe the representative blade; the three blades were previously verified as rotated copies. Thickness means the maximum upper-minus-lower gap at a common chord coordinate, using the geometric chord convention defined in SECTION_SHAPE_VERIFICATION.md. It is not skin thickness.

## Measurements

| Height (%) | Shaft-normal thickness (mm) | Local-midpoint-normal thickness (mm) | Local thickness change from preceding 5% station (mm) |
|---:|---:|---:|---:|
| 0 | 17.84 | unavailable | — |
| 5 | 20.21 | unavailable | — |
| 10 | 21.63 | 19.91 | — |
| 15 | 22.36 | 20.96 | +1.05 |
| 20 | 22.62 | 21.88 | +0.92 |
| 25 | 22.24 | 22.07 | +0.20 |
| 30 | 21.32 | 21.60 | -0.47 |
| 35 | 19.96 | 20.57 | -1.03 |
| 40 | 18.22 | 19.08 | -1.49 |
| 45 | 16.19 | 17.24 | -1.84 |
| 50 | 13.95 | 15.09 | -2.15 |
| 55 | 11.63 | 12.94 | -2.15 |
| 60 | 9.73 | 10.97 | -1.97 |
| 65 | 8.32 | 9.40 | -1.57 |
| 70 | 7.00 | 8.12 | -1.28 |
| 75 | 6.52 | 6.87 | -1.24 |
| 80 | 7.00 | 7.07 | +0.19 |
| 85 | 8.05 | 8.06 | +0.99 |
| 90 | 9.80 | 9.55 | +1.50 |
| 95 | 12.52 | unavailable | — |
| 100 | 16.56 | unavailable | — |

Local planes are perpendicular to the tangent of the chord-join-midpoint path. Near the ends, those planes intersect a blade cap before yielding a complete side-surface outline. They are intentionally unavailable; the complete shaft-normal cuts are supplied separately and are not substituted into local derivatives. A cap-intersecting clipped outline would not be comparable to the full interior sections.

## Rate and correlations

For consecutive complete local sections:

dt/dz ≈ (t_next - t_previous)/20.5, with units mm/mm of reference height.

The sampled local maximum is 22.0706 mm at 25%; the sampled minimum is 6.8736 mm at 75%. The fastest sampled thinning occurs over 45–50%: -2.1534 mm per 5%, or -0.10504 mm/mm. The 50–55% interval is nearly identical (-2.1486 mm per 5%). Thickness begins increasing again over 75–80%.

Descriptive Pearson correlations for the 16 complete local intervals:

| Thickness-rate predictor | Pearson r |
|---|---:|
| Reference height (interval midpoint) | -0.011 |
| Chord rate of change | -0.151 |
| Pitch-proxy rate of change | +0.066 |
| Midpoint-radius rate of change | -0.228 |
| Mean local midpoint-path curvature | -0.378 |

There is no strong simple linear association between thickness rate and these quantities. Near-zero correlation with height does not mean no pattern: the rate becomes more negative toward mid-height and then more positive, so a single linear trend cancels much of the variation.

Thickness itself has r=-0.934 with reference height over the complete local 10–90% interval, but this must not be interpreted as monotonic thinning: the measured series has both a maximum and minimum. Thickness also correlates with curvature (r=-0.817) in these samples; that does not establish that curvature causes the thickness variation.

These are dependent spatial samples of one deterministic CAD model, not independent experiments. No p-values or claims about other rotor designs are justified.

## Compact nonlinear approximation

For normalized reference height s=z/410, over 0.10≤s≤0.90 only:

t(s) ≈ 178.68856 s³ - 271.36881 s² + 96.28719 s + 12.34909 mm.

Its rate per axial millimetre is:

dt/dz ≈ (536.06569 s² - 542.73761 s + 96.28719)/410.

The cubic approximation has training R²=0.99853 and training RMSE=0.21944 mm. An additional 16 interleaved 2.5%-offset CAD sections, excluded from fitting, give RMSE=0.18519 mm and maximum absolute error=0.40870 mm. Its approximate maximum/minimum lie at 22.94% and 78.31%; these fitted locations are not the measured 5%-grid extrema. This is a useful descriptive compression, not the exact CAD equation or an approved replacement for it. Do not extrapolate to the blade ends.

## Files

- thickness_every_5_percent.csv: 42 rows, both plane conventions with explicit validity.
- thickness_5_percent_rates.csv: interval differences and rates; end gaps are excluded.
- thickness_correlations.csv: Pearson and Spearman descriptions.
- thickness_every_5_percent.png: thickness, change per interval and thickness/chord plots.
- thickness_5_percent_analysis.json: full measurements and polynomial fits.
- thickness_cubic_offgrid_check.json: additional off-grid CAD measurements.

The accelerated spline evaluator was checked against the earlier tensor evaluator before use. Earlier section-plane and closure checks remain documented in SECTION_SHAPE_VERIFICATION.md. Reproduce the station analysis with python tools/analyze_thickness_5pct.py.
