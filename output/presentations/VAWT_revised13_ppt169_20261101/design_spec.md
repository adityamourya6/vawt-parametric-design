<!-- ppt-master-schema: design-spec/v1 -->
# VAWT Revised Academic Proposal - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | VAWT academic proposal |
| Canvas Format | ppt169, 1280x720 |
| Page Count | 13 |
| Primary Language | en-US |
| Target Audience | Academic instructors and student peers assessing a data-driven design proposal |
| Communication Intent | Explain design encoding, evaluator responsibilities and a feasible optimization-and-verification procedure |
| Desired Audience Outcome | Understand which algorithms produce data, which select candidates, and how ten CFD cases compare finalists |
| Core Message / Ask / Action | Use inexpensive evaluation and guided search to concentrate CFD on credible candidate designs |
| Delivery Context | Five-minute live talk by three presenters, followed by five-minute Q&A |
| Artifact Afterlife | Editable PPTX and speaker notes for rehearsal and course submission |
| Reading Mode | balanced |
| Content Strategy | Use agreed research plan; distinguish proposed defaults from demonstrated results |
| Design Style | White-and-navy academic engineering diagrams |
| AI Image Acquisition Path | not applicable |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — user-approved presentation plan |
| Custom Animations | disabled — workflow default |
| Narration Audio | disabled — workflow default |
| Created Date | 2026-11-01 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 x 720 |
| viewBox | `0 0 1280 720` |
| Margins | 56 px horizontal; 40 px vertical |
| Content Area | 56, 158 to 1224, 656 |

## III. Visual Theme

### Theme Style
- **Mode**: custom
- **Mode Behavior**: State the research question, encode the design, distinguish evaluation from search, then explain verification and qualified deliverables.
- **Visual style**: custom
- **Visual Style Behavior**: White background, Arial, navy titles, blue functional emphasis, aligned native diagrams and sparse table rules; no decorative icons.
- **Theme**: Engineering blueprint influence through exact relationships and technical annotations, not decorative grid backgrounds.
- **Tone**: Academic, specific and provisional.

### Color Scheme
| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Content field; repeated proposal footer removed |
| Secondary background | #F1F5F8 | Structural grouping |
| Primary | #16324F | Titles and key numbers |
| Accent | #2E75B6 | Active relationships and focal values |
| Secondary accent | #2E75B6 | Consistent blue emphasis |
| Body text | #243746 | Explanations |
| Secondary text | #5E6D79 | Citations and qualifiers |
| Divider | #D6DFE7 | Table boundaries |

## IV. Typography System

### Font Plan
| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | Bold academic sans | Arial | | sans-serif |
| Body | Neutral academic sans | Arial | | sans-serif |
- **Title stack**: Arial
- **Body stack**: Arial

### Font Size Hierarchy
| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 28 |
| Title | 42 |
| Subtitle | 32 |
| Annotation | 24 |
| Footnote | 16 |
| Lead | 30 |
| Display | 56 |
| Section | 18 |
| Reference | 22 |

## V. Layout Principles

### Deck-wide Direction
- **Hierarchy direction**: Read the specific claim, inspect the dominant exhibit, then connect its outputs to the next process stage.
- **Composition tendency**: Actual CAD beside the opening question; responsibility tables for algorithms; closed-loop diagrams for search; case matrix and equations for CFD.
- **Cross-page continuity**: Section names and the same input-output vocabulary connect the three main parts.
- **Spacing posture**: Variable by semantic burden; large usable exhibits replace unused empty slide fields.
- **Spacing anchors**: Page margin 56; block gap 24; column gutter 36; corner radius 0; body leading 38.

## VI. Icon Usage Specification
- **Primary bundled library**: none

| Icon Path | Suitable Scenarios |
| --- | --- |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline_cad.png | 1024x768 | 1.333 | Show actual baseline helical rotor | CAD preview | Isolate the central rotor beside the research question | adaptive | user | Existing | Native saved thumbnail from verified SolidWorks assembly | native labels | cover |

## IX. Content Outline

#### Slide 01 - 01_research_question

- **Audience move**: From the previous stage to understanding the purpose and outputs of research question.
- **Relationships**: contrast: energy and ripple objectives; link: rotor inputs affect performance
- **Title**: Data-driven optimization of a helical VAWT
- **Core message**: Question: can a parameterized helical rotor improve aerodynamic energy and torque smoothness within an allowed envelope? Interacting parameters make exhaustive CFD expensive
- **Content**: Question: can a parameterized helical rotor improve aerodynamic energy and torque smoothness within an allowed envelope? Interacting parameters make exhaustive CFD expensive. This proposal uses broad model evaluation, Bayesian search and targeted CFD; no performance results exist yet.
- **Images**: baseline_cad.png, actual baseline assembly; one factual CAD view.
- **Cover impact**: State the design question and show the existing rotor without implying measured performance.
#### Slide 02 - 02_design_inputs

- **Audience move**: Distinguish fixed envelope dimensions from the six independent design inputs.
- **Relationships**: membership: five continuous inputs and one blade count; link: fixed R0 and H0 define the reference area and constrain every candidate.
- **Title**: Six inputs vary within a fixed working envelope
- **Core message**: Fix rotor height H0 and outer working radius R0; optimize shape and blade count only.
- **Content**: Fixed H=H0 and R=R0 define the same working cylinder. Reference diameter D0=2R0, area A_ref=2R0H0 and volume V_ref=pi R0^2 H0 remain fixed. Independent inputs are solidity, helical wrap, pitch offset, chord taper, wrap distribution and blade count. Five are continuous and N takes 2,3,4. Radius and height are not optimizer inputs. Check the full generated geometry against the envelope, including blade chord and pitch effects. Use the same reference area for performance normalization; this is a declared envelope-area convention, not a claim that arbitrary blade profiles have identical local projected area.
- **Visualization**: design-inputs table distinguishes two fixed dimensions and six search quantities.
- **Native-ready**: design-inputs=yes
- **Mathematical content**: D_0=2R_0,\quad A_{\mathrm{ref}}=2R_0H_0,\quad \bar c=\sigma D_0/N
- **Data class**: scenario — proposed study bounds; envelope dimensions fixed to baseline.

#### Slide 03 - 03_workflow

- **Audience move**: From the previous stage to understanding the purpose and outputs of workflow.
- **Relationships**: order: geometry, evaluation, dataset, search and final CFD; link: proposed designs return to geometry checks
- **Title**: Each candidate is rebuilt, checked and evaluated
- **Core message**: Baseline CAD to parametric generator to geometry checks
- **Content**: Nine-step workflow: baseline CAD, local-section fitting, candidate generation, geometry validity, aerodynamic evaluation, traceable output records, GP/qLogNEHVI search, feasible finalist selection and ten-case CFD comparison. New candidate batches return to geometry generation. Invalid designs are rejected before evaluation; stopping selects finalists.
#### Slide 04 - 04_cad_parameterization

- **Audience move**: Understand how the existing nonlinear CAD becomes a mathematical geometry before aerodynamic evaluation.
- **Relationships**: order: extract local sections, fit baseline shape fields, apply design inputs and rebuild; contrast: rebuilt baseline is checked against original CAD; membership: blades, arms, hubs and shaft interfaces are checked together.
- **Title**: CAD sections will define the parametric geometry
- **Core message**: Fit the existing blade shape first and reproduce the baseline before generating variants; H0 and R0 are fixed constraints.
- **Content**: Sample blade sections in their local airfoil frames. Fit cubic B-splines for baseline radius, chord, helical angle and pitch as functions of normalized span. Apply the six design inputs to those fields; rebuild blade surfaces and supporting interfaces. Before varying any input, regenerate the baseline and compare section profiles, dimensions, surface distance and blade-arm-hub-shaft contacts within declared tolerances. This geometry-fitting method is planned, not a completed comparison.
- **Mathematical content**: f_0(s)=\sum_i b_i B_{i,3}(s),\quad f_0\in\{r_0,c_0,\theta_0,\beta_0\}
- **Fact IDs**: scipy-lsq-bspline

#### Slide 05 - 05_aerodynamic_models

- **Audience move**: From the previous stage to understanding the purpose and outputs of i / model evaluation.
- **Relationships**: contrast: different models have distinct evaluation jobs and outputs
- **Title**: Each aerodynamic model has a specific job
- **Core message**: DMS gives fast mean-performance screening
- **Content**: DMS gives fast mean-performance screening. Mean actuator cylinder gives a second mean-performance estimate. Lifting-line free-vortex-wake evaluation provides Q(t) and torque fluctuation on a subset. DMS and AC are not the torque-ripple evaluator. Retain evaluator identity; calibrate on paired development cases and assess disagreements. QBlade capability for the helical geometry must pass a pilot check.
- **Visualization**: aerodynamic-responsibilities semantic table; custom grid with every declared input and output retained.
- **Native-ready**: aerodynamic-responsibilities=yes
#### Slide 06 - 06_data_and_screening

- **Audience move**: From the previous stage to understanding the purpose and outputs of i / model evaluation.
- **Relationships**: order: record data, screen inputs, assess stability and retain or freeze; membership: operate separately within blade-count categories
- **Title**: Morris screening ranks the influence of each input
- **Core message**: Record geometry parameters and validity, operating conditions, evaluator, mean power, mean torque, Cp, torque histories, ripple, convergence and runtime
- **Content**: Morris elementary-effects screening changes one continuous parameter at a time along sampled paths and records the change in energy and torque ripple. Rank inputs by average absolute effect; variability warns of nonlinear behaviour or interactions. Five continuous inputs need six evaluated designs per trajectory, repeated separately for N=2,3,4. Only consistently weak inputs across objectives and conditions may be frozen. Store design, conditions, evaluator identity, outputs and quality records.
#### Slide 07 - 07_bayesian_components

- **Audience move**: From the previous stage to understanding the purpose and outputs of ii / bayesian optimization.
- **Relationships**: link: GP predictions and constraints enter the acquisition decision; membership: enumerate three blade counts
- **Title**: Bayesian components predict and select new designs
- **Core message**: Normalize inputs and standardize objective outputs
- **Content**: Normalize inputs and standardize objective outputs. Gaussian-process regression models predict energy and ripple with uncertainty; energy can use calibrated steady estimates, while ripple uses unsteady labels. qLogNEHVI selects a constrained multiobjective batch. Enumerate N=2,3,4. Bounds plus geometry validation reject infeasible candidates. GP uncertainty is not total physical-model uncertainty.
- **Visualization**: optimizer-responsibilities semantic table; custom grid with every declared input and output retained.
- **Native-ready**: optimizer-responsibilities=yes
#### Slide 08 - 08_bayesian_loop

- **Audience move**: From the previous stage to understanding the purpose and outputs of ii / bayesian optimization.
- **Relationships**: order: fit, propose, validate, evaluate, update, refit; link: closed feedback loop
- **Title**: Every proposed batch returns to the evaluators
- **Core message**: 480 initial designs, at most 15 Bayesian batches of 12 designs for 180 additions, and 60 sealed test designs
- **Content**: 480 initial designs, at most 15 Bayesian batches of 12 designs for 180 additions, and 60 sealed test designs. Fit GP models, propose candidates, generate and validate, evaluate, append and refit. Failed candidates are logged, not given invented outputs. Stop at budget or consider a practical plateau under 1 percent hypervolume gain over three batches with acceptable validation and small expected gain relative to uncertainty. This is a proposed rule, not proof of convergence.
- **Data class**: scenario — proposed ranges, operating conditions, counts or runtime assumptions.
#### Slide 09 - 09_cfd_cases

- **Audience move**: From the previous stage to understanding the purpose and outputs of iii / cfd evaluation.
- **Relationships**: membership: five geometries each have two CFD operating points
- **Title**: CFD compares five geometries at two wind speeds
- **Core message**: Baseline and four finalists; 4 and 8 m/s at TSR=2; total 10 transient CFD operating-point cases in ANSYS Fluent
- **Content**: Baseline and four finalists; 4 and 8 m/s at TSR=2; total 10 transient CFD operating-point cases in ANSYS Fluent. Extract Q(t), mean torque, mean aerodynamic power, Cp, torque RMS and flow-field diagnostics. All comparisons use matching conditions. No mesh or solver setup details in the presentation. Numerical sensitivity checks require additional runs.
- **Visualization**: cfd-case-matrix semantic table; custom grid with every declared input and output retained.
- **Native-ready**: cfd-case-matrix=yes
- **Data class**: scenario — proposed ranges, operating conditions, counts or runtime assumptions.
#### Slide 10 - 10_performance_metrics

- **Audience move**: From the previous stage to understanding the purpose and outputs of iii / cfd evaluation.
- **Relationships**: contrast: compare candidate and baseline at identical operating points
- **Title**: Performance is judged against the same baseline
- **Core message**: Mean power equals angular speed times mean torque
- **Content**: Mean power equals angular speed times mean torque. C_P,ref uses the fixed reference working area A_ref=2R0H0 consistently for every design. Torque RMS is computed about each case mean after startup. Power gain compares candidate and baseline at each matched operating point. Study objectives: maximize the three-hour energy from 4,6,8 m/s at TSR2; minimize mean of six case-specific torque RMS values from three winds and TSR1.5,2. CFD checks two of those conditions, not the full objective.
- **Mathematical content**: \bar P=\omega\bar Q;\quad C_{P,\mathrm{ref}}=\frac{\bar P}{\frac12\rho A_{\mathrm{ref}} U^3};\quad Q_{\mathrm{RMS}}=\sqrt{\langle(Q-\bar Q)^2\rangle};\quad E_{3h}=\sum_{U\in\{4,6,8\}}\bar P(U,2)(1\,\mathrm h);\quad J_Q=\frac16\sum_{j=1}^{6}Q_{\mathrm{RMS},j}
#### Slide 11 - 11_data_budget

- **Audience move**: From the previous stage to understanding the purpose and outputs of data and cost.
- **Relationships**: membership: initial, Bayesian and sealed datasets; link: each fidelity has its declared computational cost
- **Title**: Broad screening preserves a small CFD budget
- **Core message**: 720 designs = 480 initial + 180 Bayesian + 60 sealed
- **Content**: 720 designs = 480 initial + 180 Bayesian + 60 sealed. Initial = 252 complete-trajectory Morris evaluations + 228 balanced Latin-hypercube/top-up designs. Steady = 720*24*2=34560 runs; 24=3 winds times 8 TSRs. Unsteady = (72+180+60)*6=1872 runs on 312 designs. CFD=5*2=10. Assumed serial runtimes 5 seconds, 5 minutes and 10 to 40 hours per case, giving 48,156,100 to400 hours. Total304 to604 serial hours excluding setup, failed runs and refinement. Pilot timing governs expansion; 720 is a checkpoint, not proof of sample adequacy.
- **Visualization**: compute-budget semantic table; custom grid with every declared input and output retained.
- **Native-ready**: compute-budget=yes
- **Data class**: scenario — proposed ranges, operating conditions, counts or runtime assumptions.
#### Slide 12 - 12_conclusions

- **Audience move**: From the previous stage to understanding the purpose and outputs of conclusions.
- **Relationships**: order: Pareto selection, feasibility and CFD support a qualified recommendation
- **Title**: The outcome is a supported design recommendation
- **Core message**: Choose four finalists for energy, low ripple with energy at least baseline, balanced compromise and robustness under a declared sensitivity criterion
- **Content**: Choose four finalists for energy, low ripple with energy at least baseline, balanced compromise and robustness under a declared sensitivity criterion. Recommend only feasible designs whose gain is credible against evaluation discrepancy. Deliver parametric CAD, traceable dataset, sensitivity findings, surrogate models and a CFD-checked baseline comparison. No fabrication, annual electrical-energy prediction or global optimality claim.
- **Closing impact**: Retain a qualified recommendation and tangible deliverables on screen for Q&A.
#### Slide 13 - 13_references

- **Audience move**: From the previous stage to understanding the purpose and outputs of references.
- **Relationships**: link: cited algorithms map to primary documentation
- **Title**: References and declared study assumptions
- **Core message**: Primary sources: QBlade DMS/AC, LLFVW and VAWT aerodynamic documentation; SALib Morris sampling; BoTorch qLogNEHVI and mixed-variable optimization; SciPy cubic B-spline fitting
- **Content**: Primary sources: QBlade DMS/AC, LLFVW and VAWT aerodynamic documentation; SALib Morris sampling; BoTorch qLogNEHVI and mixed-variable optimization; SciPy cubic B-spline fitting. Ranges, sampling counts, wind scenario and stopping thresholds are proposed study choices, not results or literature prescriptions.
## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match each SVG filename under notes/
- **Content**: Explain the final visible slides, label all study choices as proposed, and preserve the distinction between simulation predictions and demonstrated results.
- **Total duration**: 300 seconds; presenter 1 slides 1-5, presenter 2 slides 6-8, presenter 3 slides 9-12; slide 13 is reference material.
- **Notes style**: Natural academic speech; no narration audio.
- **Presentation purpose**: Explain the encoded research problem, data plan, optimization and limited CFD comparison.


Working-envelope correction: H0 and R0 are fixed; five continuous factors plus discrete N remain. Balanced initial Morris allocation is 3 blade-count groups x 14 trajectories x 6 points = 252; space-filling allocation is 228 (76 per blade count). The initial 72 unsteady designs may preserve four complete trajectories per blade-count group. Total 480 initial + 180 Bayesian + 60 sealed = 720 remains unchanged.

