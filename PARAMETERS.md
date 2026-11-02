# Parameter specification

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
