# QBlade helical geometry placement check

Date: 2026-11-20. Branch: `experiment/rotor-evaluator-validation`.

- Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md), committed and pushed as `6e7e921` before any helical probe run.
- Code: `aero/qblade_geometry_probe.py` (`geometry_check`). Per-panel values are in `results.json`; each `anchor_*` folder keeps its exact QBlade inputs.

## Verdict: PASS. QBlade places the CAD quarter-chord line and helix correctly

| Run (pitch-axis anchor) | Max \|radius error\| | Max \|lead error\| | Gates |
| --- | ---: | ---: | --- |
| QC (0.25c, as used in the feasibility test) | 0.30 mm | 0.35° | pass |
| LE (0.0c, twist ≈ +23 to +25°) | 0.33 mm | 0.29° | pass |
| TE (1.0c, twist ≈ −21 to −22°) | 0.33 mm | 0.42° | pass |

The limits were 1.0 mm in radius and 0.5° in lead, at all 20 panels of each run.

**Analysis bug, disclosed:** the first evaluation reported lead "errors" of exactly ±360° on some panels and failed G2 in all three runs. The cause was wrapping: the measured phase comes from `atan2`, in (−180°, 180°], while the CAD lead is unwrapped and passes 180° above about 0.3 m height. The fix wraps the difference to (−180°, 180°]. The gates and tolerances are unchanged, and the run was repeated with identical inputs. Apart from the wrap, the first evaluation's values were the same.

## What this establishes

- **Radius and helix:** QBlade's evaluation point sits on the CAD quarter-chord line within 0.33 mm radially and 0.42° in azimuth over the full 122° wrap. Radius is systematically about 0.2 mm low, consistent with straight panels between nodes (expected sag about 0.17 mm). Lead is systematically about 0.2° behind, which is small and not further explained.
- **Twist convention confirmed directly:** QBlade measures twist as the LE-outward angle from the travel tangent **at the pitch axis**. Three very different inputs (+13°, +24° and −22° twist with different anchors) land the quarter chord at the same CAD position. Straight-rotor probes separately confirmed that positive twist means LE outward, from evaluation radius rather than angle-of-attack sign.
- **Consequence for the failed feasibility test** (`../REPORT.md`): its inputs were geometrically correct. That failure (TSR 3 drift, panel-count sensitivity, strong negative Cp above TSR 2) is therefore **not an input-mapping error**. It reflects how the lifting-line model behaves on this geometry.

## What it does not establish

- Only the quarter-chord evaluation point and the chord direction implied by it are checked. QBlade still represents each section as one point on a lifting line, with a 2-point curvature correction. At c/R ≈ 0.8 the flow-curvature effects are large: the twist "seen" at the leading edge and trailing edge differs by about 46°. Whether a lifting line represents that is an aerodynamic question this check cannot answer.
- QBlade defines chords in horizontal sections here, matching the CAD export. Effects of chord defined normal to the swept blade line are not tested.

## Next decision

QBlade geometry is ruled out as the cause, so the open question is model adequacy at c/R ≈ 0.8. Two routes:
1. **Independent physics check at this chord-to-radius ratio:** an SU2 2D rotating-section case (a single horizontal section of 3 blades, unsteady, sliding or rotating frame) at one or two TSRs, compared with QBlade's 2D-equivalent prediction. This is expensive but direct.
2. **Revisit the design space:** the approved chord scale (0.8–1.2) cannot bring c/R near the validated 0.28. Whether higher-TSR or lower-solidity variants should be allowed is a design decision for you.
