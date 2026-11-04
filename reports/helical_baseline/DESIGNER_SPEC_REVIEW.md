# Review of designer-supplied specification sheet

Source: `C:\Users\adity\Downloads\CAD_Specification_Sheet_-_Vertical_Axis_Wind_Turbine.pdf`, one page. Reviewed 2 November 2026 using text extraction and the complete page displayed in Edge. The PDF is a dimensional summary, not a dimensioned construction drawing. The PDF is unchanged.

| Sheet entry | Comparison with inspected CAD | Status / action |
|---|---|---|
| Main shaft length 410 mm, OD30, bore15 | Matches native main shaft sketch and extrusion parameters. | Confirmed for the main shaft; lower extension is a separate feature. |
| Swept diameter 268 mm, from profile reference circle | Native sketches contain a 268 mm construction/reference circle. Extracted rotating geometry reaches radius approximately 137.954 mm about the shaft, giving a swept diameter approximately 275.907 mm. | Reference diameter and actual swept envelope must be distinguished. Do not use 268 mm as measured swept diameter. |
| Blade chord 98 mm | All three native dimensions attach to the sharp corner on the guide and the middle fit point of the joining spline; their point distance is 98 mm. | Confirms the intended size label, but does not define the entire contour or prove a conventional chord definition. Ask whether this point-to-point dimension is the intended optimisation chord variable. |
| Outer arc R170 and inner arc R100 | Matches all three source sketches. | Confirmed; equal radii alone do not make their complete profiles identical. |
| Leading-tip R4 and trailing-tip R2 | Inspected native closed profiles contain two circular arcs plus a cubic joining spline. No separate R4/R2 tip arcs or native tip-fillet features were found. | Unverified and inconsistent with the recovered construction if intended as literal constant-radius entities. Ask whether these are desired design targets, approximate local radii, or another revision. |
| Collar/hub OD60 and thickness15 | Inspected rotor hubs are OD45 with 18 mm axial extent. The stationary base includes an OD60 boss and a 15 mm plate, but those values do not establish an OD60 x 15 rotor collar. | Conflicts with rotor CAD; clarify component/revision. |
| Elliptical support section 30 x 8 | Matches recovered section dimensions and prior analytic support measurements. | Consistent. |
| Three blades equally spaced at120 degrees, Axis1 | Matches circular body pattern. | Confirmed. |
| Linear arm pattern along Axis1 | Native LPattern1 references the hub feature Boss-Extrude2. Upper arm is made by a body copy translated300 mm along Y, then rotated90 degrees. | Sheet simplifies or misidentifies the feature operation. Keep the native dependency chain for reproduction. |
| Two hubs | Matches the two axial hub stations. | Confirmed. Sheet leaves numerical spacing unspecified; native value is300 mm. |
| Arm Up to Surface to blade | Native arm extrusion uses Up To Surface in both directions: blade and hub. | Confirmed but incomplete in sheet. |
| Transition edge fillets R1.5 | No corresponding fillet feature was found in the audited native feature history. | Not established. Ask which edges and CAD revision the statement refers to. |
| Material not specified; nominal CAD tolerances | Material remains unspecified. | Does not supply the material or validation tolerances needed for later physical assumptions. |

## Information still absent

The sheet does not specify the helix diameter255 mm, pitch1200 mm, total twist123 degrees over410 mm, handedness/angle convention, three profile heights0/205/410 mm, spline coefficients, exact loft connector positions, or the full support datum/attachment definitions. It therefore cannot settle the remaining numerical connector question. It also does not establish operating wind speeds, rotational speeds, aerodynamic profile identity or validated performance.

## How to use the sheet

Retain it as designer-stated intent alongside the measured CAD baseline. Do not overwrite native geometric inputs with conflicting summary values. Request confirmation of the exact CAD revision and clarification of (1)268 mm swept diameter versus reference circle, (2)60 x15 collars versus45 x18 rotor hubs, and (3)R4/R2/R1.5 entities and edge locations. These discrepancies are compatible with a different revision or a summary error; the current evidence cannot select between those explanations.

The recovered native model remains the reproduction reference. Any confirmed intentional correction should be implemented as a separate version and compared with that baseline.
