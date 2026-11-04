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
