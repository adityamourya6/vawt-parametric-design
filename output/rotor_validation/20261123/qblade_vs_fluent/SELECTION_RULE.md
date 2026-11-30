# Selection rule: QBlade setting closest to Fluent (fixed before the sweep results)

Date: 2026-11-23, 09:15. At this point only the screen setting's numbers are known, and no other configuration has finished.

User decision: "we are going to compare how a particular setting predicted with lowest error mean across three designs, the one with lowest error we will take that setting". The user also said to set Cheng aside for this comparison.

## Rule
- **Reference:** Fluent GPU Cp, last-3-revolution mean, for baseline, C02 and C08 at TSR 1.25 and 1.5 (6 points).
- **Candidates:** the 7 configurations in `aero/qblade_vs_fluent_settings.py`. Each is the screen setup with one or two settings changed.
- **Eligibility:** all 6 points periodic (window change ≤ 0.01).
- **Primary metric:** **mean absolute Cp error vs Fluent** over the 6 points. Lowest wins.
- **Tie:** if two configurations are within 0.005 of each other, the one with the Fluent ranking (Kendall τ = 1) at both TSRs wins. If still tied, the one closer to the current screen setting wins (fewer changes).
- **Reported for every configuration, but not used for the choice:**
  - Cp RMS;
  - mean bias;
  - maximum error;
  - ripple RMS vs Fluent;
  - ripple ranking.

## Amendment 1 (2026-11-23 09:16, user: "include ripple error in the selection too")
Still made before any configuration other than the screen setting has a result. It replaces the primary metric and the tie rule above.

- **Score** = MAE_Cp / MAE_Cp(screen) + MAE_ripple / MAE_ripple(screen). Lowest score wins.
  - MAE is the mean absolute error vs Fluent over the 6 points.
  - Ripple is ΔCq as in screen amendment A2.
  - Cp and ripple get equal weight. Each is scaled by the current screen setting's own error, because the two have different sizes (screen: MAE_Cp 0.047, MAE_ripple 0.116). The screen setting therefore scores exactly 2.0.
- **Eligibility:** unchanged, all 6 points periodic. Ripple convergence (A4) is reported but not required: the screen setting itself fails it for C02.
- **Tie:** scores within 0.05 go to the configuration with Fluent's Cp ranking at both TSRs. If still tied, the one with fewer changes from the screen setting wins.
- MAE_Cp and MAE_ripple are also reported separately, so a configuration that only wins on one of them is visible.

## Known limits (stated now)
- 6 points from 3 designs, with no held-out designs. The chosen setting is fitted to these 3 and may not hold for others.
- Fluent itself is not validated against a measurement (it misses Cheng's measured rotor by 0.22). So "closest to Fluent" means consistent with our CFD, not proven accurate.
- If the winner is not the current screen setting, the 64-design screen must be **rerun** with the new setting (about 2–5 h, estimate). The running screen's results stay archived as the old setting.
