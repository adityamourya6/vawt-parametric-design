# Aerodynamic input foundation — 9 November 2026

The accepted CAD geometry now supplies SI horizontal-strip sections, but the
project is not yet ready to produce credible DMS or actuator-cylinder rankings.
Actual-profile low-Reynolds-number polar convergence remains incomplete.

## Geometry and force convention

`accepted_sections/` contains all ten accepted designs, with 17 stations each.
C07 remains excluded by the existing envelope rejection. These exports reuse
the recovered rational profiles, thickness/chord deformation and direct-G1
height interpolation; they do not modify any CAD geometry.

The preserved sharp anchor is the trailing edge. The farthest boundary point
defines the geometric leading edge. Each contour is normalized to unit chord,
with LE=(0,0), TE=(1,0), a counterclockwise boundary and a right-handed
chord/normal/+Y frame. This geometric LE convention still needs aerodynamic
applicability review for these unusual profiles.

Height quadrature uses dY over the active 0.410 m blade span. Integrated
section volumes differ from saved native blade volumes by 0.0179–0.0274%,
below the declared 0.2% consistency tolerance. This is an integral consistency
check, not a replacement for prior native boundary validation. Outer radius
and active swept area are sampled at 17, 33 and 65 height positions; this
sampling is not a rigorous continuous envelope bound.

Positive geometric rotation moves X toward Z, so angular velocity is about
−Y and driving torque is −My. Relative flow is wind plus induction minus
omega cross position. The shared kernel computes sectional lift, drag,
quarter-chord pitching moment and shaft torque in SI units. It contains no
induction solver. Horizontal-strip and lifting-line frames are distinguished;
normal-plane resection for a 3D lifting-line method remains pending.

## Real XFOIL probe

The external executable came from the [official XFOIL distribution](https://web.mit.edu/drela/Public/web/xfoil/).
The downloaded XFOIL6.99.zip SHA256 is
`e13e8fe5cc38d8ac2626e9d3b17643bdcfaa63791619f042afdaa7cd103bcb08`.
Each polar JSON records the executable hash and exact numerical request.
No executable or downloaded source archive is vendored here.

| Probe | Reynolds number | Converged / requested |
|---|---:|---:|
| NACA 0012 backend smoke control | 200,000 | 3 / 3 |
| Actual default bottom, 160 panels / 200 iterations | 100,000 | 0 / 3 |
| Same actual shape, expanded angles | 200,000 | 2 / 6 |
| Same actual shape, higher-Re diagnostic | 500,000 | 6 / 6 |
| Actual shape, 240 panels / 400 iterations / VACC=0 | 100,000 | 3 / 5 |

The last probe converged at −8°, 4° and 8°, and failed at −4° and 0°.
It changes both panel resolution and acceleration, so it does not isolate
which adjustment helped. Higher-Re success cannot fill lower-Re gaps.
The NACA control checks the backend only; it is never substituted for the
actual design. Convergence itself does not establish physical accuracy,
especially for these high-drag and sometimes nonmonotonic static results.

Failed points retain null coefficients and their raw logs. The cache keys
include shape, Re, transition settings, numerical controls and executable
identity. Interpolation cannot cross failed points or extrapolate in angle
or Re. Production lookup rejects all current unvalidated polars; diagnostic
lookup requires an explicit opt-in. No 360-degree extrapolation, dynamic
stall, support losses, Cp, turbine power or validated torque ripple is supplied.

`default_geometry.json` is an earlier pilot export. `accepted_sections/` is
the complete current geometry export, with volume checks and source hashes.
Older raw probes retain their original binary-byte artifact hashes alongside
portable LF-normalized hashes where migrated. Raw logs and command files
provide reproducible evidence of both success and failure.

## Next work

Establish usable actual-section polar coverage at operating Re, including
panel/transition sensitivity and intermediate-height profiles. Assess the
leading-edge convention and alternative validated polar sources if XFOIL
continues to fail. Then implement and benchmark the documented DMS closure,
followed by the independent actuator-cylinder model. Until those gates pass,
the geometry is exported but aerodynamic evaluation remains pending.
