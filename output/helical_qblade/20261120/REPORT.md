# Helical CAD rotor in QBlade LLFVW: preregistered feasibility test

Date: 2026-11-20. Branch: `experiment/rotor-evaluator-validation`.

- Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md), committed and pushed as `e588ce9` before any helical run.
- Code: `aero/helical_qblade.py`. `python -m aero.helical_qblade campaign` takes about 30 minutes; `plot` redraws the figure.
- Geometry derived from the accepted `doe1105base` export is in `stations.json`. Each case folder keeps its exact QBlade inputs, log and per-step history.

## Verdict: FAIL (feasibility). The route cannot yet be used to rank helical designs.

| Gate | Value | Result |
| --- | --- | --- |
| F2: all runs complete | 5/5 complete | – |
| F2: every 3-revolution window change ≤ 0.01 | TSR 3.0: −0.154 | **fail** |
| F3: 2.5° step at peak (TSR 1.5) changes Cp ≤ 0.02 | 0.134 → 0.127 | pass |
| F3: 40 panels at peak changes Cp ≤ 0.02 | 0.134 → 0.114 (0.021) | **fail** |
| F4: Cp below the Betz limit | max 0.134 | pass |
| F4: circulation iterations below cap | max 25 of 100 | pass |

![feasibility](cp_feasibility.png)

| TSR | Cp, exported pitch (LE outward) | Cp, twist sign flipped (LE inward) |
| ---: | ---: | ---: |
| 1.0 | 0.062 | −0.336 |
| 1.5 | 0.134 | −1.104 |
| 2.0 | −0.174 | −3.244 |
| 2.5 | −0.653 | −6.904 |
| 3.0 | −1.426 (still drifting) | −12.43 |

These numbers use a **surrogate NACA 0021 polar** and a **provisional 6 m/s** wind. They are not performance estimates for the design.

## What the failure shows

1. **The blade geometry is far outside the validated range.** Horizontal chord is about 0.10 m at a quarter-chord radius of about 0.12 m, so c/R ≈ 0.8 and Nc/R_ref ≈ 2.2. The RVAT checks that passed had c/R = 0.28 and Nc/R = 0.84. A lifting line evaluates each section at one point with a 2-point curvature correction, and that is a strong assumption when the chord is almost as long as the radius. The panel-count sensitivity and the high-TSR drift are consistent with this, though they do not prove it.
2. **Pitch representation dominates the answer.** The exported chord is 11.7–13.9° leading-edge-outward relative to the tangent at its quarter-chord radius. For a straight chord this long on this radius, a chord tangent to the circle at mid-chord would already appear about (c/4)/R ≈ 12° off tangent when measured at the quarter chord. The "pitch" is therefore mostly a geometric consequence of chord length and reference point, and its aerodynamic meaning depends on where QBlade takes its twist reference and how it applies curvature. The flipped-sign sensitivity shows the scale of the risk: Cp goes from slightly positive to about −1 at TSR 1.5.
3. **The twist sign is inferred, not documented.** It was inferred from QBlade's own angle-of-attack output on a straight rotor, and the reasoning is recorded in the preregistration. The geometric check below would settle it.
4. **Physically consistent pattern, not evidence.** Very high-solidity rotors typically peak at low TSR, and the primary curve peaks at TSR 1.5. That shape is plausible but proves nothing.

## Next steps, in priority order

1. **Verify the QBlade blade geometry against the CAD.** Export QBlade's blade surface from the GUI, or read its panel coordinates, and compare the leading and trailing edge positions with the export at each station. This settles the twist-reference and sign questions directly. It is cheap, and it is needed before any helical number can mean anything.
2. **Get an independent check at this chord/radius ratio.** Two options: a single-operating-point CFD of one rotating section (the SU2 backend already runs), or a published high-solidity measurement close to c/R ≈ 0.8. That would show whether a lifting line is usable here at all, before any polar work.
3. **Find polars for the recovered profiles at Re ≈ 4e4 to 1.2e5,** only after steps 1 and 2. An earlier XFOIL probe on these profiles converged poorly at 1e5.
4. **Design implication to discuss.** At this solidity the useful operating range may be confined to low TSR. Whether that is acceptable is a design question for you, not a modelling one.

## Scope

- No CAD, accepted geometry, operating policy or E387 work was changed.
- The RVAT evaluator conclusions are unaffected: the route is provisionally adequate for straight rotors with c/R about 0.28.
- Nothing here validates or ranks the helical designs.
