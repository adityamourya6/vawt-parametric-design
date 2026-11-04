# Q&A preparation

## Meet Shah — geometry and scope

**Why hold height and working space fixed?** To compare designs within the same spatial allowance. Guide radius can vary, but the complete blade surface must fit inside the fixed outer limit.

**Total twist versus distribution?** Total twist is the bottom-to-top angular change. Distribution determines where along the height it occurs. The proposed coefficient preserves the endpoints and initially excludes reversal.

**What has been completed?** CAD extraction and mathematical surface reproduction. Fresh native loft generation and controlled parameter changes remain under development. Geometric reproduction does not establish aerodynamic performance.

**Why these parameters?** They control radial placement, angular wrap, its distribution, section size, thickness and blade number. This is a deliberately limited design family. Sensitivity screening will help assess which inputs matter within the chosen bounds.

## Aditya Saravanagupta — evaluation and optimisation

**Why multiple evaluators?** They supply complementary information and expose disagreement. Agreement alone does not establish accuracy. Benchmark and paired-case comparisons are needed before combining estimates.

**Why Bayesian optimisation?** It selects new evaluations using predicted performance and uncertainty when evaluations have a limited budget. It proposes parameter values, then the actual evaluators label each proposal.

**Does the GP uncertainty cover physical error?** No. It describes the surrogate’s predictive uncertainty under its assumptions. Aerodynamic model discrepancy must be assessed separately.

**Does the stopping rule prove the global optimum?** No. It is a budget and progress rule, supported by validation. Report the best supported trade-offs found within the explored domain.

**How does dimensionality reduction work?** After screening, fix only inputs with weak and stable effects across both objectives and conditions. Blade count is assessed separately. This is variable screening, not automatically PCA.

## Aditya Mourya — data, CFD and conclusions

**Are 720 designs and ten CFD cases guaranteed sufficient?** No. These are planned budgets. Pilot runtime, solver reliability and validation error determine whether they are adequate. Ten CFD cases support selected-condition comparisons, not full-envelope validation.

**Why sixty sealed tests?** Keep an independent final assessment. Do not use them to tune the optimiser, surrogate or calibration. Use separate development validation during iteration.

**What is the data-quality trade-off?** Fast models allow broad design coverage but have model limitations. Unsteady and CFD evaluations provide more detailed evidence for fewer designs, at greater computational cost.

**What is the energy objective?** The deck proposes a three-hour operating scenario. Its wind-condition durations must be explicitly specified before implementation. It is scenario energy, not annual energy production.

**What does the common power coefficient mean?** It uses the fixed allowed-envelope area to compare output per available footprint. Record conventional power coefficient with each rotor’s actual swept area separately when reporting aerodynamic efficiency.

**Have gains been demonstrated?** No. This presentation is a proposal. The final recommendation requires validated geometry, evaluated candidates and matched baseline comparisons.

## Before rehearsal

- Agree on pronunciation: DMS, actuator cylinder, Gaussian process, q-log-NEHVI and torque RMS.
- Use one operator for slide advance and rehearse both handovers.
- Do not read the equations symbol by symbol. Explain their role and point to the relevant block.
- Stop speaking after slide 12. Keep slide 13 available for Q&A.
- Parameter ranges, thickness transformation, evaluator calibration and scenario durations remain implementation decisions to resolve. Do not present them as validated choices.
