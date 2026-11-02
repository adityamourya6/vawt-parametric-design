# Approved VAWT presentation brief

12 total slides. Five-minute talk plus Q&A. Three presenters; 100 seconds each. White/navy academic template, Arial, 16:9; clear algorithms, duties, inputs and outputs. CFD limited to ten cases, with operating speeds and outputs, no mesh/setup exposition. Research proposal, no invented results.

## 1. Data-driven optimization of a helical VAWT
Question: can a parameterized helical rotor improve aerodynamic energy and torque smoothness within an allowed envelope? Interacting parameters make exhaustive CFD expensive. This proposal uses broad model evaluation, Bayesian search and targeted CFD; no performance results exist yet.

## 2. Eight inputs encode size, loading and blade shape
D, H, solidity, helical wrap, pitch offset, chord taper, wrap distribution and blade count. Seven continuous inputs plus N in {2,3,4}. Proposed pilot bounds relative to the baseline. Derived R=D/2 and mean chord=solidity*D/N. Fix airfoil, material and construction assumptions for the campaign; finalize clearances, envelope and structural limits before sampling.

## 3. Three stages connect evaluation to design selection
Baseline CAD to parametric generator to geometry checks. Valid inputs enter model evaluation and the dataset. Bayesian optimization proposes new parameters, which return through geometry validation and evaluation. Selected finalists and baseline enter final CFD comparison. Generation, validators and optimization remain planned.

## 4. Each aerodynamic model has a specific job
DMS gives fast mean-performance screening. Mean actuator cylinder gives a second mean-performance estimate. Lifting-line free-vortex-wake evaluation provides Q(t) and torque fluctuation on a subset. DMS and AC are not the torque-ripple evaluator. Retain evaluator identity; calibrate on paired development cases and assess disagreements. QBlade capability for the helical geometry must pass a pilot check.

## 5. Performance records support sensitivity screening
Record geometry parameters and validity, operating conditions, evaluator, mean power, mean torque, Cp, torque histories, ripple, convergence and runtime. Morris screens seven continuous parameters in each blade-count category; compare N separately. Only freeze consistently weak inputs across objectives and conditions. Initial Morris design: 3 blade counts times 10 trajectories times 8 points = 240. 72 unsteady initial cases can preserve 3 whole trajectories per blade count; this is preliminary ripple screening, not evidence that sensitivity has converged.

## 6. Bayesian components predict and select new designs
Normalize inputs and standardize objective outputs. Gaussian-process regression models predict energy and ripple with uncertainty; energy can use calibrated steady estimates, while ripple uses unsteady labels. qLogNEHVI selects a constrained multiobjective batch. Enumerate N=2,3,4. Bounds plus geometry validation reject infeasible candidates. GP uncertainty is not total physical-model uncertainty.

## 7. Every proposed batch returns to the evaluators
480 initial designs, at most 15 Bayesian batches of 12 designs for 180 additions, and 60 sealed test designs. Fit GP models, propose candidates, generate and validate, evaluate, append and refit. Failed candidates are logged, not given invented outputs. Stop at budget or consider a practical plateau under 1 percent hypervolume gain over three batches with acceptable validation and small expected gain relative to uncertainty. This is a proposed rule, not proof of convergence.

## 8. Ten CFD cases compare five geometries at two speeds
Baseline and four finalists; 4 and 8 m/s at TSR=2; total 10 transient CFD operating-point cases in ANSYS Fluent. Extract Q(t), mean torque, mean aerodynamic power, Cp, torque RMS and flow-field diagnostics. All comparisons use matching conditions. No mesh or solver setup details in the presentation. Numerical sensitivity checks require additional runs.

## 9. Performance is judged against the same baseline
Mean power equals angular speed times mean torque. Cp uses the declared projected swept area consistently, including any change in radial shape. Torque RMS is computed about each case mean after startup. Power gain compares candidate and baseline at each matched operating point. Study objectives: maximize the three-hour energy from 4,6,8 m/s at TSR2; minimize mean of six case-specific torque RMS values from three winds and TSR1.5,2. CFD checks two of those conditions, not the full objective.

## 10. Broad screening preserves a small CFD budget
720 designs = 480 initial + 180 Bayesian + 60 sealed. Initial = 240 complete-trajectory Morris evaluations + 240 balanced Latin-hypercube/top-up designs. Steady = 720*24*2=34560 runs; 24=3 winds times 8 TSRs. Unsteady = (72+180+60)*6=1872 runs on 312 designs. CFD=5*2=10. Assumed serial runtimes 5 seconds, 5 minutes and 10 to 40 hours per case, giving 48,156,100 to400 hours. Total304 to604 serial hours excluding setup, failed runs and refinement. Pilot timing governs expansion; 720 is a checkpoint, not proof of sample adequacy.

## 11. The outcome is a supported design recommendation
Choose four finalists for energy, low ripple with energy at least baseline, balanced compromise and robustness under a declared sensitivity criterion. Recommend only feasible designs whose gain is credible against evaluation discrepancy. Deliver parametric CAD, traceable dataset, sensitivity findings, surrogate models and a CFD-checked baseline comparison. No fabrication, annual electrical-energy prediction or global optimality claim.

## 12. References and declared study assumptions
Primary sources: QBlade DMS/AC, LLFVW and VAWT aerodynamic documentation; SALib Morris sampling; BoTorch qLogNEHVI and mixed-variable optimization. Ranges, sampling counts, wind scenario and stopping thresholds are proposed study choices, not results or literature prescriptions.