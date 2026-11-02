# Published CAD references

Checked and downloaded on 2026-09-24. These are reference downloads; the project's selected wind baseline has not been changed.

## UNH Reference Vertical Axis Turbine (UNH-RVAT)

- Authors: Peter Bachant and Martin Wosnik; full attribution is preserved in `UNH-RVAT/source_metadata.json`.
- CAD: https://doi.org/10.6084/m9.figshare.1062009
- License: CC BY 4.0, as specified by the repository.
- Three STEP files are saved in `UNH-RVAT/`, including simplified models with and without hubs.
- Published configuration: three NACA 0020 blades, diameter 1 m, height 1 m, chord 0.14 m.
- Experimental study: https://doi.org/10.3390/en9020073
- Related CFD study: https://arxiv.org/abs/1604.02611
- The experimental validation is in water. This is a useful cross-flow turbine geometry reference; those measurements do not directly validate a wind simulation.

## Reference Model 2, UNH 1:6 scale

- Authors: Peter Bachant, Martin Wosnik, Budi Gunawan, and Vincent Neary.
- CAD: https://doi.org/10.6084/m9.figshare.1373870
- License: CC BY 4.0, as specified by the repository.
- Original ZIP saved in `RM2-1to6/`. Its STEP file inventory is saved in `archive_contents.json`; no native SolidWorks files were found in this ZIP.
- Includes manufacturing assemblies and simplified simulation geometry, with separate blades, shaft/hubs, and struts.
- Experimental paper: https://doi.org/10.1371/journal.pone.0163799
- This is a water-tested turbine with tapered blades. Do not confuse the 1:6 model with the full-scale RM2 assembly.
- A separate official full-scale release lists native SolidWorks and neutral formats: https://mhkdr.openei.org/submissions/378 (not downloaded here).

## Verification and recommendation

Downloads were checked against the MD5 hashes supplied by the Figshare API. Original metadata is retained beside each download. This verifies download integrity, not CAD topology or geometric accuracy; these downloaded models have not yet been inspected in SolidWorks.

STEP geometry does not carry the original SolidWorks sketches, equations, and feature history. For broad parameter variation, a native parametric reconstruction remains useful.

For the current wind project, retain the published Raciti Castelli geometry as the intended baseline while improving or manually rebuilding the native model. A public author-released Castelli CAD download was not verified during this search. UNH-RVAT is the simplest verified downloadable reference for inspecting an established cross-flow rotor and comparing blade outlines, but switching to it changes the experimental benchmark.
