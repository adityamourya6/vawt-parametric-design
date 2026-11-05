# Nonlinear twist implementation plan

Implementation status: the quadratic law, dependent frames/connectors, native
3D guide, candidate gates and declared native trials are implemented. The native
equation curve missed the existing guide tolerance, so the planned controlled
spline fallback is used. See ../output/helical_control_trials/step05/VERIFICATION.md
for actual results, retained endpoint failures and the measured approximately
0.006 mm alternate-guide loft representation limitation. The production a=0
helix still passes its strict baseline comparison.

## Agreed geometry and sign convention

The proposal records `theta = theta_bottom + signed_Phi * [s + a*s*(1-s)]`.
For the reproduced blade, s=0 is the bottom, s=1 is the top, and the global
angle decreases from 198 to 75 degrees. Therefore signed_Phi is -Phi when Phi
is the positive 123-degree twist magnitude used by the current design file.
Keeping the upper phase fixed gives the equivalent implemented form:

```
theta(s) = theta_top + Phi * [1-s-a*s*(1-s)]
dtheta/ds = -Phi * [1+a*(1-2*s)]
G(s) = [R*cos(theta(s)), H*s, R*sin(theta(s))]
```

Angles convert to radians before trigonometric evaluation. H remains 410 mm,
theta_top remains 75 degrees, and R_max remains 137.9674914715258 mm. The
approved a interval is [-0.4, 0.4]; |a|<1 keeps angular progression monotonic.
Positive a concentrates angular change nearer the bottom; negative a nearer
the top. Endpoints and total twist stay fixed; the middle section moves.

## Implementation steps

1. Centralize the angle and dependent frame law. Apply it consistently to the
   guide, original three section placements, and recovered connector landmarks.
   Retain the current code path exactly for a=0 and test its baseline export.
2. Create a native 3D guide for a!=0. Prefer the analytic native equation curve
   API if its parameter and coordinate behavior can be verified. Otherwise use
   a controlled spline representation with documented approximation checks.
   Do not change arbitrary guide points independently of the analytic law.
3. Check all three guide/profile intersections and dense guide samples against
   the analytic law. Record coordinate residuals, radius, height, angular
   progression, endpoint/total twist and any approximation tolerance.
4. Build fresh guided lofts and reuse the native rebuild/body/connector/profile
   checks and conservative fixed-radius gate. Preserve typed failures and
   rejected candidates. Local geometric success is not full-domain feasibility.
5. Add tests for a=0 identity, fixed endpoints, shifted midpoint, derivative
   sign across the approved interval, connector mapping and input validation.
   Run fresh native baseline, positive/negative perturbations, approved endpoint
   trials, and a combined thickness/distribution case. Check an analytic-guide
   identity path if a new guide representation is used.
6. Preserve native source CAD, close idle generated documents, record the actual
   validation scope in CHANGELOG and reports, commit and push each completed
   step on experiment/helical-design-controls. Keep main unchanged.

## Acceptance scope

Accept an individual candidate only after native solid and fixed radial checks
pass with guide evidence attached. Report approximation and representation
effects separately from intended nonlinear geometry. Blade-count replication,
rotor spacing, supports, assembly overlaps, CFD and physical performance are
outside this implementation step.

Source: reports/VAWT_workflow_learning_report.md, section 5, interpreted using
the verified world-coordinate anchor convention in output/profile_placement/README.md.
