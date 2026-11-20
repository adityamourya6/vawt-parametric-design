# Amendment A (preregistered addition): actual wrapped CAD section in SU2

Written while the original campaign (`PREREGISTRATION.md`, `d5323b8`) was running. At that point only the QBlade 2D results and partial control histories existed; no target or design-section CFD result had been seen. **This amendment adds cases and does not change any gate or case of the original study.**

## Why
Inspecting the recovered sections (`aero/profile_polars.py`, `output/profile_polars/20261120/sections.png`) showed the following:
- The doe1105base horizontal sections are **conformally wrapped**. At every inspected station the camber line stays 0.125–0.128 m from the rotation axis, and a fitted camber circle is centred 5–8 mm from the axis.
- The ~9% camber is therefore the blade following its own circular path. The 12.8° "pitch" (chord line against the tangent at the quarter chord) is mostly the same geometric effect: the angle between an arc's chord and its tangent at the quarter point is about 0.25·c/R ≈ 11.5°.
- The original target case (straight NACA 0021 pitched 12.8° LE-out) keeps that angle but discards the compensating camber, so it is **not representative of the design**. It still answers the narrower preregistered question: lifting-line adequacy for a straight-chord blade at c/R ≈ 0.8.
- XFOIL on the mid-height section (development probe) converged only over limited positive angles: none at Re 3e4, at most 12.5° at Re 1e5, and with a non-physical Reynolds trend. So a QBlade polar for this section is not yet reliable, whereas CFD needs no polar.

## Added cases
- `design_s8_tsr{1.0,1.5,2.0}`: the exact station-8 (mid-height, h = 0.205 m) CAD contour of doe1105base, 3 blades, placed as exported and scaled to unit chord.
  - qc radius 1.2418 chords, so c/R = 0.805.
  - Mapping (X, Y) = (z, x)/c keeps the approved travel direction counterclockwise; LE is about 45° ahead of TE.
- All other settings identical to the original base cases: compressible SA URANS, Mach 0.05, ωRc/ν = 3.6e5 with R = quarter-chord radius, 2° step, 20 inner iterations at CFL 100, 10 revolutions, base mesh rules.
- Mesh: 28,498 cells, minimum scaled Jacobian 0.258.
- Reynolds number is matched to the target cases so that **only geometry differs**. The real operating value at 6 m/s is about 3.6e4 × TSR (about 5e4 at TSR 1.5), where fully turbulent RANS is not credible. Absolute values are therefore not design performance.

## Gates and declared prediction
- **AN1 (numerical):** each design case's last-3 against previous-3 revolution Cp change is ≤ 0.01. The original N2 time-step and mesh checks on the target case are taken as indicative for this geometry; they are not repeated.
- **Declared prediction:** if the conformal-wrapping explanation is right, the design section gives **higher** 2D Cp than the straight pitched NACA 0021 target at TSR 1.5 and 2.0. This is a recorded prediction for interpretation, not an acceptance gate.

## What it will and will not tell us
- **Will:** whether the actual wrapped blade shape produces positive power in 2D CFD over TSR 1–2, and how strongly the straight-chord representation misleads.
- **Will not:** give validated performance, cover 3D or helical effects, or reflect the real operating Reynolds number.
