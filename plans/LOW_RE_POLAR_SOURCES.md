# Measured low-Reynolds polars for thick symmetric sections: source search

Date: 2026-11-20. Purpose: decide which polar route (XFOIL-only, or hybrid with Sheldahl stall) is closer to measurements at the rotor's blade Reynolds number of about 5e4–1e5. The two routes disagree on the sign of Cp. Status: **search only. No data downloaded or used yet.**

## Best candidate
- **Rogowski, Mikkelsen, Michna, Wiśniewski (2025)**, "Aerodynamic performance analysis of NACA 0018 airfoil at low Reynolds numbers in a low-turbulence wind tunnel", *Advances in Science and Technology Research Journal* 19(2):136–150, DOI 10.12913/22998624/195556. Licence: CC BY 4.0, according to the DTU Orbit record.
  - Static NACA 0018 at Re 30k–160k, with a wide angle range reaching post-stall (the abstract prints "-190 to +20 deg").
  - Measured with wall pressure taps, a pressure rake and a force gauge, and compared against XFOIL and 2D CFD.
  - The abstract reports a large drop in zero-lift drag between Re 30k and 160k.
  - Covers the rotor's Re band, including deep stall, from a single facility. This is the source needed to check both routes.
  - The full-text PDF (orbit.dtu.dk/files/386706920/Aerodynamic_performance.pdf) could not be fetched automatically (HTTP 403). It needs a manual download. Whether the paper has tabulated values, or only plots that would need digitising, is unknown.

## Other leads
- **Durham University study:** NACA 0018 at Re 60k–140k, full incidence range. Its repository page refused automated access, so authors and data availability are unverified.
- **Timmer (2008)**, *Wind Engineering*, NACA 0018 at Re 1.5e5–1e6. Above our band, but a clean baseline; Clmax is about 1.06 at Re 3e5.
- **Harmonic-pitching NACA 0018 study** (arXiv 2501.06722 / *Energies* 18(11):2884). Compares CFD with DTU low-turbulence tunnel data at Re 80k and 160k. This is the source of the earlier figure, Clmax ≈ 0.80 at about 8° at Re 8e4.
- **An "annotated database" of NACA 0018 low-Re coefficients** (a literature compilation). Its authors and access are unverified. Its abstract notes that prediction tools often contradict experiments at low Re.
- **No measured NACA 0021 data at 5e4–1e5 was found.** Correction: the designs' unwrapped sections are **11–16% thick**, not about 21% (21% was the old stand-in polar). NACA 0018 data is therefore a near-match from the thick side.

## Update (2026-11-20)
The paper was downloaded from the publisher's open-access PDF and archived with its hash (`references/aero/rogowski2025_naca0018/`). It has **no data tables**. The values used are the ones stated in the text (`stated_values.json`). A notable one: at Re 5e4, Clmax is only 0.435, at 3°. The check is preregistered in `output/profile_polars/20261120/low_re_measured_check/PREREGISTRATION.md`.

## Proposed use (needs approval before any download)
1. Download the Rogowski et al. PDF (CC BY 4.0), archive it with a hash under `references/aero/`, and extract or digitise the NACA 0018 polars at about 5e4 and 1e5.
2. Preregister a comparison of the XFOIL-only and hybrid NACA 0018 polars at those Re against this data: Clmax, stall angle, Cd at 0° and post-stall Cd.
3. Use the result to choose, or build, the polar route for the optimiser. This changes no CAD or bounds.
