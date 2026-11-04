from pathlib import Path
import json
W=Path(__file__).resolve().parents[1]/'output/presentations/VAWT_locked_sampling'
notes={
'slide_01':'We aim to improve aerodynamic energy and reduce torque fluctuation within a fixed working space. Data-driven design helps us explore interacting geometry choices while limiting expensive CFD.',
'slide_02':'Height remains 410 millimetres. The six variables control guide radius, total twist, twist distribution, chord scale, thickness ratio and blade count. Guide radius differs from the outer limit: the entire blade surface must fit inside it.',
'slide_03':'First evaluate the Morris designs and analyse sensitivity. Fix only consistently weak inputs after checks, then sample the remaining variables. Keep all original observations unchanged. Bayesian optimisation proposes further designs before we select finalists for CFD.',
'slide_04':'We recovered the section arcs, joining splines, blade surfaces and baseline helix from CAD. The proposed equations vary section dimensions and guide shape, then place the profiles for lofting. Parametric modelling is ongoing: native loft reconstruction and parameter changes still need validation.',
'slide_05':'DMS divides flow into upwind and downwind streamtubes. It iterates flow reduction until momentum and blade forces agree, then integrates mean torque and power. This gives fast screening labels. Our adapter must verify geometry support, section polars, units and convergence.',
'model_ac':'The actuator-cylinder implementation uses a cylindrical loading surface and one mean induction estimate. It gives a second mean-performance prediction under different assumptions. Keep both model outputs and inspect disagreement; combining them requires suitable development calibration data.',
'model_wake':'The unsteady model evolves the wake and returns torque over time. After discarding startup, we calculate mean torque and torque RMS over complete late revolutions. This supplies ripple labels for sensitivity and optimisation. Duration and time resolution need convergence checks.',
'slide_06':'This example changes twist, then radius, then chord, one at a time. After simulation, adjacent designs reveal each change’s effect. Five continuous inputs require six designs per full path. Fourteen paths for each blade count give 252 designs, assessed for both energy and ripple.',
'sampling_reduction':'If thickness is consistently weak, check fixing it at its CAD default. The old Morris rows keep their tested thicknesses. New space-filling and Bayesian designs use the fixed value. Replace duplicate proposals and retain full historical inputs in the surrogate.',
'slide_07':'Gaussian processes learn objective responses and uncertainty from evaluated designs. The acquisition function chooses batches expected to improve the energy–ripple trade-off. Future proposals obey fixed inputs before searching; we do not overwrite suggestions afterwards. Evaluators provide the actual labels.',
'slide_08':'Propose twelve designs, check geometry, evaluate and update. Fifteen batches allow 180 additions. Small hypervolume gain over three batches can trigger stopping with acceptable validation. Keep sixty tests sealed. A plateau alone does not prove the global optimum.',
'slide_09':'CFD compares baseline and four finalists at two winds, giving ten cases. Use matched tip-speed ratio and each rotor’s swept radius. Evaluate mean power, scenario energy and torque fluctuation. The two final conditions are selected checks, not validation of the full scenario.',
'slide_11':'The initial 480 designs combine 252 Morris and 228 space-filling designs. Including additions and sealed tests gives 720 total. Full two-objective screening needs 492 unsteady designs. Finalists target energy, low ripple, a normalised compromise, or gains that survive small input changes. Robustness checks need extra evaluations.',
'slide_13':'References are available for the question session.'
}
for stem,s in notes.items():(W/'notes'/f'{stem}.md').write_text(s,encoding='utf-8')
plan=json.loads((W/'page_plan.json').read_text())
seconds=[15,22,20,28,20,18,20,25,25,23,22,25,27,0]
outline=['# Revised presentation rehearsal plan','Target 4:50 plus 10 seconds of buffer. Speaker notes contain the short script; expanded details remain on the slides. Rehearse aloud to establish delivery time.']
for i,(page,t) in enumerate(zip(plan['pages'],seconds),1):outline.append(f"Slide {i}: {t} seconds - {Path(page['svg']).stem}")
count=sum(len(notes[Path(p['svg']).stem].split()) for p in plan['pages'][:-1])
outline.append(f'Total spoken words, excluding references: approximately {count}.')
(W/'rehearsal_plan.md').write_text('\n\n'.join(outline),encoding='utf-8')
print('Spoken words',count,'planned seconds',sum(seconds))
