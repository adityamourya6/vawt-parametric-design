"""Prepare the approved three-speaker talk and native-deck notes."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'output/presentations/VAWT_updated'
OUT=ROOT/'output/presentations/VAWT_speaker_pack'
OUT.mkdir(exist_ok=True)
scripts={
1: "Our project asks whether we can improve a helical vertical-axis wind turbine’s energy output while reducing torque fluctuations within a fixed working space. We use data-driven design because evaluating every combination through CFD would be expensive.",
2: "Blade height stays at 410 millimetres. We vary guide radius, total twist, twist distribution, chord scale, thickness ratio and blade count. Guide radius locates the blade’s reference path; the outermost blade surface must still fit inside the fixed radius limit. Total twist sets the end-to-end rotation, while distribution controls where that rotation occurs along the height.",
3: "Each candidate starts as parameter values. We generate its CAD geometry, check its validity and envelope, evaluate aerodynamic performance, and store the results. The Bayesian optimiser then proposes new candidates from the accumulated evidence.",
4: "We recovered the section arcs, joining splines, blade surfaces and baseline helix from CAD. These equations reproduce the existing geometry. Our proposed equations then change section dimensions and guide shape before placing and lofting the profiles. Parametric modelling is still ongoing: the fresh native loft and parameter changes require validation. Once we can generate and check candidates, Aditya will explain their evaluation.",
5: "We plan to use several aerodynamic evaluators with different jobs. Double multiple streamtube, or DMS, provides fast mean-performance estimates. The actuator-cylinder model provides a second estimate and reveals disagreement. An unsteady wake model supplies torque histories needed to assess fluctuations. These models must be benchmarked for our rotor before we trust their rankings.",
6: "Morris screening measures how changing each input affects energy and torque fluctuation. We repeat screening for each blade count. Only inputs with consistently weak effects across objectives and operating conditions may be fixed, reducing the search dimension.",
7: "Gaussian-process models learn the relationship between parameters and performance, predicting both objectives and uncertainty. The acquisition function, called q-log-NEHVI, selects candidates expected to improve the energy–fluctuation trade-off. Blade count is handled as a discrete choice. Geometry checks restrict feasible candidates. The optimiser proposes values; the aerodynamic evaluators supply their performance labels.",
8: "We propose twelve designs per batch, evaluate them, and update the dataset. The budget allows fifteen batches. Small improvement over three batches can trigger stopping, provided validation is acceptable. Sixty test designs remain sealed. Aditya Mourya will explain how we compare the finalists.",
9: "We reserve ten CFD cases: the baseline and four finalists, each at four and eight metres per second. Comparisons use matched wind and tip-speed ratio, with rotational speed calculated for each rotor’s swept radius.",
10: "We assess aerodynamic energy and torque fluctuation. Mean power comes from torque and rotational speed. Torque RMS measures variation about mean torque. A common envelope reference area supports footprint-based power comparisons. The search uses more operating conditions than the final two-condition CFD check.",
11: "Our planned dataset contains 480 initial designs, up to 180 Bayesian additions, and sixty sealed test designs. Initial sampling combines 252 Morris designs and 228 space-filling designs. Fast models provide broad coverage, while unsteady models evaluate a subset. Runtime estimates are provisional and need pilot measurements.",
12: "We will select an energy leader, a low-fluctuation design, a balanced compromise and a robust alternative. Deliverables include the CAD generator, traceable dataset, sensitivity and surrogate models, and CFD comparison. These are planned outcomes, not completed optimisation results. Thank you.",
13: "References are available for questions. This slide is not part of the prepared five-minute speech."
}
timings={1:15,2:35,3:20,4:35,5:25,6:20,7:30,8:25,9:20,10:25,11:25,12:15}
groups=[('Meet Shah (mts8512)',range(1,5),'01_Meet_Shah'),('Aditya Saravanagupta (as22404)',range(5,9),'02_Aditya_Saravanagupta'),('Aditya Mourya (at7382)',range(9,13),'03_Aditya_Mourya')]
combined=['# VAWT five-minute presentation: speaker scripts','Use this pack with VAWT_clear_equations_and_status.pptx. The same visible slides are retained in the speaker-notes edition. Target 4 minutes 50 seconds plus 10 seconds of buffer. Timings include pauses and pointing to the slides. Rehearse aloud; word counts alone do not establish delivery time.']
for name,slides,stem in groups:
    count=sum(len(re.findall(r"\b[\w’-]+\b",scripts[i])) for i in slides)
    seconds=sum(timings[i] for i in slides)
    parts=[f'# {name}',f'Slides {slides.start}–{slides.stop-1}. Target: {seconds//60}:{seconds%60:02d}. Approximately {count} spoken words.']
    for i in slides:parts += [f'## Slide {i} — {timings[i]} seconds',scripts[i]]
    content='\n\n'.join(parts)+'\n'
    (OUT/f'{stem}.md').write_text(content,encoding='utf-8')
    combined+=parts
    print(name,count,'words',seconds,'seconds')
for i,s in scripts.items():(W/f'notes/slide_{i:02}.md').write_text(s,encoding='utf-8')
(OUT/'Full_speaker_script.md').write_text('\n\n'.join(combined)+'\n',encoding='utf-8')
qa='''# Q&A preparation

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
'''
(OUT/'QA_and_rehearsal.md').write_text(qa,encoding='utf-8')
