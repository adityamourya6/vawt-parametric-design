# Meet Shah (mts8512)

Slides 1–4. Target: 1:45. Approximately 188 spoken words.

## Slide 1 — 15 seconds

Our project asks whether we can improve a helical vertical-axis wind turbine’s energy output while reducing torque fluctuations within a fixed working space. We use data-driven design because evaluating every combination through CFD would be expensive.

## Slide 2 — 35 seconds

Blade height stays at 410 millimetres. We vary guide radius, total twist, twist distribution, chord scale, thickness ratio and blade count. Guide radius locates the blade’s reference path; the outermost blade surface must still fit inside the fixed radius limit. Total twist sets the end-to-end rotation, while distribution controls where that rotation occurs along the height.

## Slide 3 — 20 seconds

Each candidate starts as parameter values. We generate its CAD geometry, check its validity and envelope, evaluate aerodynamic performance, and store the results. The Bayesian optimiser then proposes new candidates from the accumulated evidence.

## Slide 4 — 35 seconds

We recovered the section arcs, joining splines, blade surfaces and baseline helix from CAD. These equations reproduce the existing geometry. Our proposed equations then change section dimensions and guide shape before placing and lofting the profiles. Parametric modelling is still ongoing: the fresh native loft and parameter changes require validation. Once we can generate and check candidates, Aditya will explain their evaluation.
