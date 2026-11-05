# Coupled radius, twist and section-scale trial

This experimental candidate combines guide radius 126.5 mm, total twist
120 degrees and uniform section scale 1.02. Height remains 410 mm, upper global
phase 75 degrees, nonlinear-twist coefficient 0 and thickness-ratio multiplier 1.
The blade-count metadata remains 3; the output is one isolated blade.

The input is `designs/helical_coupled_trial.json`; native output is under
`output/native_loft_reconstruction/param03coupled/`. The derived pitch is
1230 mm and the three section angles are 195, 135 and 75 degrees at
heights 0, 205 and 410 mm.

## Verified results

- Native rebuild returned True with one solid body and zero reported faults.
- All 303 joining-spline samples passed; maximum difference was 5.93e-14 mm.
- All nine transformed connector landmarks passed; maximum error 2.32e-10 mm.
- Guide anchor maximum error was 6.21e-13 mm, below the 1e-4 mm guide gate.
- Native volume query returned 416275.197220421 mm3. Save/export reported zero
  errors and warnings. SLDPRT and IGES are retained.
- Radial sample maximum was 137.80530563052608 mm. The conservative bound,
  including its numerical guard, is 137.81606408273916 mm.
- Against fixed R_max 137.9674914715258 mm, conservative radial clearance is
  **0.15142738878662954 mm**. The radial status is `inside_conservative_bound`.
- The native feature tree and displayed body were inspected in isometric view.

Moving the guide inward allows this combined scale/twist change to fit the
default envelope. The earlier scale-plus-only and twist-minus-only cases
exceeded it. This is one checked combination, not proof that all combinations
within the preliminary bounds are feasible.

## Candidate gate

`python tools/verify_helical_candidate.py param03coupled` combines the recorded
native checks with the fixed-radius gate and records
`accepted_native_blade_and_radius=true` in `candidate_verification.json`.
It independently recomputes the radial classification rather than trusting a
stored pass label. Failed gates retain a rejection record and exit nonzero.
Native files and source report fingerprints are retained; text fingerprints
normalize CRLF to LF for stable comparisons after Git checkout.

Twelve automated tests pass. Added negative checks reject native faults inside
the radius, valid solids outside it despite a spoofed pass label, and mismatched
envelope limits. Python compilation and whitespace checks pass.

`cad_cleanup.json` records closing the now-idle baseline document and keeping
only the coupled trial open and active. No saved reference or baseline geometry
was changed or deleted.

## Scope

Acceptance here covers this native single blade and its radial enclosure only.
It does not validate a complete rotor, spacing between blades, support contact,
structural adequacy, aerodynamic performance, CFD or physical tests. Independent
thickness deformation, nonlinear twist and rotor replication remain subsequent
work on this experimental branch.
