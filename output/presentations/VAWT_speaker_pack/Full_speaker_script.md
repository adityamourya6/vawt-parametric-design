# VAWT five-minute presentation: speaker scripts

Use this pack with VAWT_clear_equations_and_status.pptx. The same visible slides are retained in the speaker-notes edition. Target 4 minutes 50 seconds plus 10 seconds of buffer. Timings include pauses and pointing to the slides. Rehearse aloud; word counts alone do not establish delivery time.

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

# Aditya Saravanagupta (as22404)

Slides 5–8. Target: 1:40. Approximately 185 spoken words.

## Slide 5 — 25 seconds

We plan to use several aerodynamic evaluators with different jobs. Double multiple streamtube, or DMS, provides fast mean-performance estimates. The actuator-cylinder model provides a second estimate and reveals disagreement. An unsteady wake model supplies torque histories needed to assess fluctuations. These models must be benchmarked for our rotor before we trust their rankings.

## Slide 6 — 20 seconds

Morris screening measures how changing each input affects energy and torque fluctuation. We repeat screening for each blade count. Only inputs with consistently weak effects across objectives and operating conditions may be fixed, reducing the search dimension.

## Slide 7 — 30 seconds

Gaussian-process models learn the relationship between parameters and performance, predicting both objectives and uncertainty. The acquisition function, called q-log-NEHVI, selects candidates expected to improve the energy–fluctuation trade-off. Blade count is handled as a discrete choice. Geometry checks restrict feasible candidates. The optimiser proposes values; the aerodynamic evaluators supply their performance labels.

## Slide 8 — 25 seconds

We propose twelve designs per batch, evaluate them, and update the dataset. The budget allows fifteen batches. Small improvement over three batches can trigger stopping, provided validation is acceptable. Sixty test designs remain sealed. Aditya Mourya will explain how we compare the finalists.

# Aditya Mourya (at7382)

Slides 9–12. Target: 1:25. Approximately 163 spoken words.

## Slide 9 — 20 seconds

We reserve ten CFD cases: the baseline and four finalists, each at four and eight metres per second. Comparisons use matched wind and tip-speed ratio, with rotational speed calculated for each rotor’s swept radius.

## Slide 10 — 25 seconds

We assess aerodynamic energy and torque fluctuation. Mean power comes from torque and rotational speed. Torque RMS measures variation about mean torque. A common envelope reference area supports footprint-based power comparisons. The search uses more operating conditions than the final two-condition CFD check.

## Slide 11 — 25 seconds

Our planned dataset contains 480 initial designs, up to 180 Bayesian additions, and sixty sealed test designs. Initial sampling combines 252 Morris designs and 228 space-filling designs. Fast models provide broad coverage, while unsteady models evaluate a subset. Runtime estimates are provisional and need pilot measurements.

## Slide 12 — 15 seconds

We will select an energy leader, a low-fluctuation design, a balanced compromise and a robust alternative. Deliverables include the CAD generator, traceable dataset, sensitivity and surrogate models, and CFD comparison. These are planned outcomes, not completed optimisation results. Thank you.
