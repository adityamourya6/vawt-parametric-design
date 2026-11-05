# Parameter specification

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
| `twist_distribution` | Fixed at baseline; nonlinear guide variation is rejected | 0 |
| `thickness_ratio_multiplier` | Fixed at baseline; thickness deformation is rejected | 1 |
| `blade_count` | Fixed at 3 as design metadata; output is one isolated blade | 3 |

Height stays fixed at 410 mm and upper global phase at 75 degrees. The middle
section height is H/2; section angles are `75 + Phi*(1-s)` degrees at normalized
height s. Helix pitch is `360*H/Phi` mm and revolution count is `Phi/360`.
Neither pitch nor dependent section heights can be supplied independently.

Uniform section scaling multiplies both arc radii, arc centres and spline
control points in the local radial/tangential frame. It preserves circular arcs
and the existing thickness-to-chord ratio. It does not implement the separate
approved thickness-ratio multiplier. Connector targets follow the same placement
and scaling map rather than remaining pinned to old world coordinates.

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
profile/guide/connector checks instead. Rotor replication, blade spacing,
support regeneration, assembly intersections, CFD and physical validation remain
outside this first single-blade control implementation.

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
