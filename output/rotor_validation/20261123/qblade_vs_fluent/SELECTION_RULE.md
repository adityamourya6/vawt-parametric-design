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

## Known limits (stated now)
- 6 points from 3 designs, with no held-out designs. The chosen setting is fitted to these 3 and may not hold for others.
- Fluent itself is not validated against a measurement (it misses Cheng's measured rotor by 0.22). So "closest to Fluent" means consistent with our CFD, not proven accurate.
- If the winner is not the current screen setting, the 64-design screen must be **rerun** with the new setting (about 2–5 h, estimate). The running screen's results stay archived as the old setting.
