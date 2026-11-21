# Low-Reynolds stall evidence for thick symmetric foils (Re 4e4–1.6e5)

Date: 2026-11-20. Code: `aero/cactus_polars.py`.
Data: Sandia CACTUS section files (Sheldahl & Klimas format), BSD-3-Clause, pinned commit `4ae4faf`, archived with hashes in `references/aero/sheldahl_cactus/`.

## Why
The corrected 3D helical model gives negative power at 6 m/s with the hybrid polar (XFOIL attached + Sheldahl NACA 0021 stall) and positive power with XFOIL alone (`output/helical_qblade/20261121/REPORT.md`). At 6 m/s the blades run at Re ≈ 4e4–9e4, so the question is which stall behaviour is credible there.

## Comparison (first lift maximum above 2°, linear-in-α, log-Re interpolation)
| Source | Re 4e4 stall / Cl_max | Re 8e4 | Re 1.6e5 | Cl at 15°, Re 8e4 |
| --- | --- | --- | --- | ---: |
| Sheldahl NACA 0015 (CACTUS) | 7° / 0.57 | 8° / 0.72 | 10° / 0.83 | 0.19 |
| Sheldahl NACA 0018 (CACTUS) | 7° / 0.48 | 9° / 0.66 | 10° / 0.80 | 0.21 |
| Sheldahl NACA 0021 (CACTUS) | 7° / 0.34 | 9° / 0.59 | 11° / 0.74 | 0.39 |
| NACA 0021 multi-Re (QBlade sample; used by the hybrid) | ≈ 6.5° / 0.54 | 9° / 0.78 | 10° / 0.95 | 0.25 |
| Measured NACA 0018, DTU low-turbulence tunnel, as cited in [arXiv 2501.06722](https://arxiv.org/pdf/2501.06722) | – | 7.95° / 0.80 | 13.99° / 1.03 | – |
| XFOIL, unwrapped doe1105base station 8 | no stall before about 20° | | | about 1.0 |

## Findings
1. Every measured-based source agrees on **early stall (7–10°) and a lift collapse to Cl ≈ 0.2–0.4** at Re ≤ 1e5. XFOIL's delayed stall is the outlier, consistent with the NACA 0021 check in `../xfoil_reliability/REPORT.md`.
2. **Maximum lift is uncertain by about ±0.2:**
   - the measured NACA 0018 at 8e4 is 0.80, against 0.66 in the synthesized Sheldahl 0018;
   - the two "NACA 0021 Sheldahl" copies differ by up to 0.16 in Cl;
   - the Sheldahl tables below about 3.6e5 are synthesized, and the cited source notes strong sensitivity to tunnel turbulence at these Reynolds numbers.
3. **Thickness trend:** thinner sections (0015) have higher Cl_max at low Re. The designs' unwrapped sections are 11–15% thick, closer to 0015 than to the 0021 used in the hybrid route.

## Consequences
- The hybrid route's pessimistic result at 6 m/s is **supported in kind** by independent data. The XFOIL-only route's positive result relies on stall behaviour these data contradict.
- The preregistered routes stay as specified. A better-matched variant (stall data from NACA 0015, the nearest thickness, or interpolated by thickness) could be tested next as a separately preregistered route. The expected effect is a moderately higher Cl_max; it should not change the qualitative low-Re picture.
- **Design implication, not established:** at the approved size and 6 m/s, the rotor operates in a Reynolds regime where measured thick-foil data show weak lift. This should be weighed when choosing the design point; see the wind-speed sweep.
