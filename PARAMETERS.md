# Parameter specification

See [the mathematical model and generation workflow](MATHEMATICAL_MODEL.md) for the complete equations, coordinate conventions, dependencies and a worked current candidate.

## Native helical blade controls (experimental branch)

This section concerns the reproduced 410 mm helical blade, separate from the
published straight Castelli rotor below. Its design file is
`designs/helical_native_baseline.json`. The approved preliminary bounds remain
in `designs/approved_parameter_bounds.json`; being inside those bounds does not
establish native CAD feasibility or performance.

| Input | Current implementation | Baseline |
| --- | --- | ---: |
| `guide_radius_mm` | Moves the sharp-corner guide and dependent section anchors | 127.5 mm |
| `total_twist_deg` | Sets angular progression from fixed upper phase; pitch is derived | 123 degrees |
| `chord_scale` | Uniformly scales each original outline about its sharp corner, preserving its t/c | 1 |
| `twist_distribution` | Quadratic guide-angle redistribution with fixed endpoint angles and total twist; moves the middle section and its connectors | 0 |
| `thickness_ratio_multiplier` | Stretches each input outline normal to its fixed recovered baseline chord; native/radial gates still apply | 1 |
| `blade_count` | 2, 3 or 4 equally spaced exact native body copies in the rotor builder | 3 |

Height stays fixed at 410 mm and upper global phase at 75 degrees. The middle
section height is H/2; section angles are `75 + Phi*(1-s-a*s*(1-s))` degrees at
normalized height s, with `a = twist_distribution`. This matches the proposal's
signed-Phi convention using signed_Phi=-Phi for the verified handedness. End
angles remain 75+Phi and 75 degrees, while the midpoint is 75+Phi*(0.5-a/4).
Positive a concentrates angular change toward the bottom; negative a toward
the top. The approved |a|<=0.4 interval is monotonic because
`dtheta/ds = -Phi*(1+a*(1-2*s))` never changes sign.

For a=0 the native constant-pitch helix is retained, with pitch `360*H/Phi` mm.
For a!=0 there is no constant pitch: the angular-rate-equivalent local pitch
magnitude is `360*H/[Phi*(1+a*(1-2*s))]`. The derived `helix_pitch_mm` is null for
those designs, and endpoint/middle local pitches are recorded separately.
Revolution count remains Phi/360. Dependent angles, pitch and heights cannot be
supplied independently.

The nonlinear guide is a native 3D spline through 101 end-dense points derived
from this analytic law, checked at 1001 native parameters and at all three
profile intersections. The native equation-curve trial exceeded the existing
1e-4 mm guide tolerance and was not adopted. Section frames, guide anchors and
loft connector targets all use the same centralized angle function.

At guide radius 126.5 mm, a=+/-0.1 passes native and radial gates; a=-0.4 fails
native loft creation and a=+0.4 exceeds R_max. An integrated candidate at R=125,
Phi=120, a=0.1, section scale 1.02 and k_t=1.02 passes with about 0.807056 mm
conservative clearance. Use `designs/helical_nonlinear_candidate.json` as its
editable input example.

The forced spline-guide identity control at a=0 differs from the original loft
by approximately 0.006 mm in sampled surface comparisons and fails strict
baseline reproduction. Wrapping the spline as a reference-curve feature did not
remove that effect. Therefore production a=0 keeps the original helix and still
passes the strict baseline comparison. This representation dependence near
a=0 is a recorded precision limitation, not a certified continuous match to the
original native loft. See `output/helical_control_trials/step05/VERIFICATION.md`.

Uniform section scaling multiplies both arc radii, arc centres and spline
control points in the local radial/tangential frame. It preserves circular arcs
and the existing thickness-to-chord ratio. Independent thickness uses
`q_new = chord_scale * (q_chord + k_t*q_normal)` about the line from the sharp
anchor to the farthest baseline boundary point. Chordwise coordinates and the
anchor stay fixed, while input-sketch t/c is multiplied by k_t. Camber relative
to that chord line also scales; this is not a camber-preserving map. Circular
arcs are represented as exact rational quadratic splines when k_t differs from
1. The ordinary k_t=1 path retains native circular arcs and its original
baseline comparison. Connector targets follow the same affine map.

The 0.98/1.02 thickness trials at guide radius 126.5 mm passed native and radial
checks. At that radius, k_t=0.8 failed native loft creation and k_t=1.2 exceeded
the fixed envelope. The preliminary input range remains a proposal domain,
not a certified feasible interval. Input-sketch t/c scaling does not imply the
same multiplier on every interior slice of the finished loft. See
`output/helical_control_trials/step04/VERIFICATION.md` for the representation
control, source measurements and retained rejections.

`outer_radius_limit_mm` is now fixed at **137.9674914715258 mm**, adopting the
recorded conservative enclosure of the reproduced default blade at the user's
request on 4 November 2026. The source and numerical guard are recorded in
`designs/helical_envelope_default.json`. Historical null-limit trial inputs remain
unchanged; newly built designs must use the fixed default limit. The envelope checker records a sampled lower radius and a conservative
upper bound from positive-weight NURBS control hulls after knot refinement.
Horizontal end caps of the valid closed four-face blade are covered by the side
boundary bound. Its statuses are `pending_limit`, `outside`,
`inside_conservative_bound`, or `inconclusive`. No design is accepted against an
unspecified historical limit or solely because a coarse sample is inside it.

Example in a running SolidWorks session:

```powershell
python tools/run_native_loft.py --build-loft mynewrun --design designs/helical_native_baseline.json
python tools/screen_helical_envelope.py mynewrun
python tools/verify_helical_candidate.py mynewrun
```

Use a new run name to preserve artifacts. The baseline alone can be compared
against the original with `python tools/compare_native_loft.py mynewrun`.
Perturbations intentionally differ from that geometry and use transformed
profile/guide/connector checks instead. The single-blade builder remains a component
builder; blade count is applied by the separate rotor command below. Support
regeneration, support intersections, CFD and physical validation remain pending.

The candidate verifier combines native-body and radial checks, records a typed
acceptance or rejection, and exits nonzero on rejection. Its acceptance flag is
explicitly limited to the native isolated blade and its radius. The coupled
trial in `designs/helical_coupled_trial.json` fits the default enclosure with
approximately 0.151427 mm conservative clearance; see
`output/helical_control_trials/step03/VERIFICATION.md`.

All lengths in JSON are millimetres, angles are degrees, and the generator converts to SolidWorks API metres. The section coordinates are local sketch X/Y on the standard Top Plane. In the installed template, these correspond to global X/-Z and the rotor extrudes along global +Y. Earlier documentation incorrectly called this the global Z axis.

## Implemented in the first builder

| Input | Meaning | Baseline | Source status |
| --- | --- | ---: | --- |
| `rotor_diameter_mm` | Diameter at each blade's defined pitch axis | 1030 | Published rotor diameter; pitch-axis interpretation is our modelling convention |
| `blade_height_mm` | Straight blade extrusion height | 1456.4 | Published experimental height |
| `blade_count` | Equal-spaced blade count | 3 | Published |
| `blade_chord_mm` | Constant chord | 85.8 | Published |
| `airfoil_family` | Section construction family | `NACA_00XX` | NACA 0021 is published; the family restriction is ours |
| `blade_thickness_ratio` | Maximum section thickness divided by chord | 0.21 | Published NACA 0021 |
| `trailing_edge_thickness_mm` | Flat trailing-edge thickness | 0.3792 | Reported in subsequent reconstructions |
| `blade_pitch_deg` | Rotation of chord from local tangent toward radial direction | 0 | Our initial assumption |
| `pitch_axis_chord_fraction` | Chord fraction placed on rotor radius | 0.5 | Our modelling convention; source attachment location needs verification |
| `blade_azimuth_offset_deg` | Orientation of blade 1 | 0 | Coordinate convention |
| `airfoil_points_per_surface` | Interpolation stations on each surface of the continuous spline | 80 | Numerical implementation choice |
| `profile_tolerance_mm` | Optional maximum sampled CAD-curve deviation from the analytic section | 0.005 | Our geometric acceptance tolerance |

The builder creates blade solids only. Each outline is a continuous spline around the leading edge, closed with a straight segment across a finite trailing edge. Automatic inference is bypassed so blade orientation cannot change the section geometry. It creates a fresh part for each design, so changing JSON and rebuilding creates a new native SolidWorks model. Actual spline coordinates and high-accuracy solid volumes are checked before export; checks are saved beside the model.

## Required for a complete rotor; publication values not yet verified

These are deliberately not assigned invented baseline values. They are the next inputs to add to the schema and builder:

| Group | Inputs |
| --- | --- |
| Blade span variation | Root/mid/tip chord, thickness ratio, twist, sweep, lean, tip-cap shape |
| Shaft | Diameter, length, position relative to blade span, wall thickness if hollow |
| Hub | Hub diameter, axial height, blade/strut joint dimensions |
| Struts | Number of levels, each level's Z position, section profile, chord/width, thickness, pitch, attachment chord fraction, radial overlap |
| Manufacturing | Blade skin thickness, fillets, bolt holes, clearances, material |

Derived values such as blade spacing (`360 / blade_count`), radius (`diameter / 2`), swept area, and solidity must be calculated from inputs. They should not be independently set in the design file. A full CAD recreation will require drawings or documented assumptions for the shaft, hub, and struts.

## Sources

- Raciti Castelli, Englaro, and Benini, *The Darrieus wind turbine: Proposal for a new performance prediction model based on CFD*, Energy (2011): https://doi.org/10.1016/j.energy.2011.05.036
- Published geometry table and reconstruction: https://journals.sagepub.com/doi/10.1177/0309524X221084980
- Independent reconstruction with finite trailing edge and strut attachment discussion: https://uwe-repository.worktribe.com/index.php/OutputFile/7260521


## Native blades-only rotor

After the source blade passes its candidate gate, generate an equally spaced
rotor around global Y:

```powershell
python tools/build_helical_rotor.py twist06combined myrotor --count 3
```

Alternatively use `--design designs/helical_nonlinear_candidate.json`; all source
geometry inputs must match except name and blade count. The command verifies
source fingerprints, creates a fresh multibody part from rigid body copies,
checks each native copy at 100 corresponding underlying-surface samples, and
checks every body pair using native minimum distance and Boolean intersection.
Imported bodies are static; rebuild the source and rerun the command after
changing blade shape. A new output run name is required.

The 2/3/4-blade combined nonlinear trials pass, with minimum blade separations
210.852/126.351/75.940 mm respectively. Rotations preserve the source radial
bound; a further 1e-6 mm numerical guard leaves 0.807055 mm conservative radial
clearance. These are blades-only parts with no supports or shaft. Evidence:
`output/helical_rotors/VERIFICATION.md`.


## Dependent support experiment

`python tools/build_helical_supports.py count3final mySupportedRun` creates a
fresh part from the accepted blades, preserved central shaft/hubs and six
newly trimmed elliptical arms. Its reference inputs and limited verification
are in `output/helical_supports/VERIFICATION.md`. Each arm uses the twist angle
at its own recovered Y station plus the native angular offset; it is trimmed
against the actual blade and central solids. The two-, three- and four-blade examples
pass contacts, temporary unions, nonpenetration and radial checks. Sampled joint coverage also passes on all three cases;
structural/CFD validation remains separate.


After a supported rotor passes its native gate, use
`python tools/check_support_coverage.py mySupportedRun` to create separate
coverage evidence. This compares each trimmed end-face mesh projected along
its arm axis with the full elliptical section area, using two refinements,
and checks 101 native contact points per interface. Criteria are maximum gap
1e-4 mm, relative fine projected-area error 1e-3 and relative refinement change
1e-3. Archived meshes and CSV samples support independent recomputation.
This is a sampled assessment, not exact continuous coverage or a manufacturing
tolerance. The original native validation reports remain preserved.
