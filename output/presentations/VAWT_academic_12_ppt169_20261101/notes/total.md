# 01_research_question

Our research question is whether changing a helical rotor can increase aerodynamic energy while reducing torque fluctuation within an allowed envelope. Interacting geometric inputs make exhaustive CFD expensive. We therefore propose inexpensive evaluation, Bayesian search and targeted CFD. This is a proposal; no performance results are claimed.

---

# 02_design_inputs

The design has seven continuous inputs and a discrete blade count. Diameter and height control size, solidity controls coverage, and wrap, pitch, taper and wrap distribution control blade geometry. The listed ranges are provisional baseline-relative bounds. Radius and mean chord are derived, avoiding redundant inputs. We hold airfoil, material and construction assumptions fixed within the campaign and finalize feasibility limits before sampling.

---

# 03_workflow

The baseline assembly is available, while the helical generator and automated pipeline remain to be developed. We first resolve CAD contacts and clearances. Every candidate then passes geometry checks and performance evaluation. Bayesian search proposes new inputs using the growing dataset. Only the shortlisted geometries reach the final CFD comparison.

---

# 04_aerodynamic_models

The evaluator contains three aerodynamic methods with different jobs. The double multiple streamtube model provides rapid mean-performance screening. The mean actuator cylinder gives a second mean estimate and exposes disagreement between models. An unsteady lifting-line free-vortex-wake model produces torque histories and ripple. We retain each evaluator’s identity and calibrate using paired development cases. Agreement between inexpensive models does not establish accuracy. The helical wake-model setup must first pass a benchmark and capability check.

---

# 05_data_and_screening

Each record links a design to its operating conditions, evaluator, outputs and quality information. Dimensionality starts at eight. Morris screening evaluates the seven continuous inputs within each blade-count category; blade count is compared separately. We assess sensitivity for both energy and ripple. An input is frozen only when its influence remains consistently small across relevant conditions; the reduced dimension is not predetermined.

---

# 06_bayesian_components

The optimizer uses Gaussian-process regression to predict both objectives and their uncertainty. Energy can use calibrated steady estimates, while ripple uses unsteady observations. Bounds and geometry checks restrict allowable designs. The qLogNEHVI acquisition function selects a batch expected to improve the feasible energy–ripple trade-off, balancing predicted performance and uncertainty. Blade counts two, three and four are enumerated. Surrogate uncertainty does not include every source of physical-model error.

---

# 07_bayesian_loop

After the initial dataset, the optimizer proposes twelve designs per batch. Each proposal is generated, checked, simulated and recorded before fitting the models again. We plan up to fifteen batches, or one hundred eighty additions. Failed candidates are logged rather than assigned invented performance. We may consider early stopping when hypervolume improvement remains below one percent for three batches, provided validation is acceptable and expected gains are small. This practical threshold does not prove convergence. Sixty sealed designs are excluded from fitting and selection.

---

# 08_cfd_cases

CFD compares the baseline and four finalists at four and eight metres per second, giving ten operating-point cases. Both use a tip-speed ratio of two, so rotational speed follows wind speed and rotor radius. ANSYS Fluent supplies torque histories, mean torque, power, power coefficient and torque fluctuation. Flow fields help interpret discrepancies. Numerical sensitivity checks require additional runs.

---

# 09_performance_metrics

We calculate mean aerodynamic power from rotational speed and mean torque. The power coefficient normalizes power by the wind power through the declared swept area. Torque RMS measures fluctuation about each case mean after startup. Power gain compares each candidate with the baseline under matching conditions. The search objectives use three-hour energy and six-case mean torque RMS; the two CFD conditions check only part of that scenario.

---

# 10_data_budget

The checkpoint contains seven hundred twenty designs: four hundred eighty initial, one hundred eighty Bayesian additions and sixty sealed tests. Initial sampling combines complete Morris trajectories with space-filling designs. Steady models cover all designs, unsteady evaluation covers three hundred twelve, and CFD covers five geometries. The serial-time estimates use assumed per-case costs and require pilot measurement. Broad inexpensive coverage supports exploration; fewer detailed evaluations assess discrepancies and finalists.

---

# 11_conclusions

The four finalist roles are energy leader, low ripple with baseline-level energy, balanced compromise and a robust alternative. Deliverables include the parametric generator, dataset, sensitivity findings, surrogate models and CFD comparison. We will recommend feasible gains supported by evaluation evidence, within tested conditions, without claiming a global optimum or prototype performance.

---

# 12_references

These primary references document the aerodynamic models, Morris screening and Bayesian algorithms. Parameter ranges, sampling counts, operating scenarios and stopping thresholds are our proposed study choices. The conclusions remain the main discussion slide during questions.