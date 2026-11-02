# 01_research_question

We ask whether a helical rotor can produce more aerodynamic energy with smoother torque within fixed height and radius. Interacting inputs make exhaustive CFD expensive, so we combine inexpensive evaluation, Bayesian search and targeted CFD.

---

# 02_design_inputs

Height and outer working radius stay fixed at their baseline values. Five continuous inputs control solidity and blade shape; blade count takes two, three or four. Diameter and mean chord are derived. Every candidate must fit the same working cylinder, and comparisons use its fixed reference area. The search bounds still require feasibility checks.

---

# 03_workflow

The workflow begins with CAD and fitted shape fields. Every generated design passes geometry checks, aerodynamic evaluation and data recording. Bayesian search proposes new batches, which repeat those steps. Once stopping criteria are met, four finalists join the baseline for ten CFD cases.

---

# 04_cad_parameterization

We will sample sections in the blade’s local frames and fit cubic B-splines for radius, chord and angles along normalized height. Six inputs modify shape and blade count while height and outer radius stay fixed. We rebuild blades and supporting interfaces, regenerate the baseline, and compare profiles, dimensions, surface distances and part contacts before accepting any variants.

---

# 05_aerodynamic_models

The aerodynamic methods have distinct jobs. Double multiple streamtube and actuator-cylinder models provide inexpensive mean-performance estimates. An unsteady lifting-line free-vortex-wake model provides changing torque and ripple. Evaluator identity is retained, and the helical setup must pass benchmark and capability checks.

---

# 06_data_and_screening

Morris is a sensitivity-screening method. Along each sampled path, we change one continuous input at a time and evaluate the change in energy and ripple. Average absolute effect indicates importance; variability can flag nonlinear behaviour or interactions. Five continuous inputs require six designs per path, repeated within each blade-count category. Only consistently weak inputs may be frozen; their number is not predetermined.

---

# 07_bayesian_components

The optimizer uses Gaussian-process regression to predict both objectives and their uncertainty. Energy can use calibrated steady estimates, while ripple uses unsteady observations. Bounds and geometry checks restrict allowable designs. The qLogNEHVI acquisition function selects a batch expected to improve the feasible energy–ripple trade-off, balancing predicted performance and uncertainty. Blade counts two, three and four are enumerated. Surrogate uncertainty does not include every source of physical-model error.

---

# 08_bayesian_loop

After the initial dataset, the optimizer proposes twelve designs per batch. Each proposal is generated, checked, simulated and recorded before fitting the models again. We plan up to fifteen batches, or one hundred eighty additions. Failed candidates are logged rather than assigned invented performance. We may consider early stopping when hypervolume improvement remains below one percent for three batches, provided validation is acceptable and expected gains are small. This practical threshold does not prove convergence. Sixty sealed designs are excluded from fitting and selection.

---

# 09_cfd_cases

CFD compares the baseline and four finalists at four and eight metres per second, giving ten operating-point cases. Both use a tip-speed ratio of two, so rotational speed follows wind speed at the same fixed rotor radius. ANSYS Fluent supplies torque histories, mean torque, power, power coefficient and torque fluctuation. Flow fields help interpret discrepancies. Numerical sensitivity checks require additional runs.

---

# 10_performance_metrics

We calculate mean aerodynamic power from rotational speed and mean torque. The power coefficient normalizes power by the wind power through the fixed reference working area. Torque RMS measures fluctuation about each case mean after startup. Power gain compares each candidate with the baseline under matching conditions. The search objectives use three-hour energy and six-case mean torque RMS; the two CFD conditions check only part of that scenario.

---

# 11_data_budget

The checkpoint contains seven hundred twenty designs: four hundred eighty initial, one hundred eighty Bayesian additions and sixty sealed tests. Initial sampling uses two hundred fifty-two Morris designs and two hundred twenty-eight space-filling designs. Steady models cover all designs, unsteady evaluation covers three hundred twelve, and CFD covers five geometries. The serial-time estimates use assumed per-case costs and require pilot measurement. Broad inexpensive coverage supports exploration; fewer detailed evaluations assess discrepancies and finalists.

---

# 12_conclusions

The four finalist roles are energy leader, low ripple with baseline-level energy, balanced compromise and a robust alternative. Deliverables include the parametric generator, dataset, sensitivity findings, surrogate models and CFD comparison. We will recommend feasible gains supported by evaluation evidence, within tested conditions, without claiming a global optimum or prototype performance.

---

# 13_references

The references document the evaluators, Morris screening, Bayesian search and B-spline fitting. Our ranges, sampling counts and operating scenarios are proposed choices. The conclusions slide remains the discussion reference during questions.