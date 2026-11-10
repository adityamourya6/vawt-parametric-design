# Independent NACA 0021 development fixture

These four source files are selected unchanged from the NLR catalog archive
identified in `manifest.json`. Read the complete adjacent license notice.
Credit: DOE/NREL/ALLIANCE and Bidadi, Vijayakumar, Sharma, Sprague (2026),
DOI [10.7799/3014033](https://doi.org/10.7799/3014033).

The provider labels the two conditions Re=270,000 and Re=2,000,000. The
2,000,000 files are byte-identical to the archive's files labeled Sheldahl.
The source files do not include their full experimental/synthesis history;
do not characterize every row as a direct wind-tunnel measurement. In
particular, synthesized thick-airfoil polars have known limitations.

Cl and Cd have different angle nodes. The loader interpolates each separately
within its own bounds, then interpolates in log(Re). Negative incidence uses
the declared symmetric-airfoil parity (odd Cl, even Cd). This extends the
source's positive-angle coverage by an assumption, not new measurements.
There is no high-angle or Reynolds extrapolation. Source digitization leaves
the Re270k Cd lower endpoint slightly above zero incidence; the loader does
not silently snap or invent a zero-angle value. No Cm data are provided.

This is a fixture for a separate straight-bladed development rotor. It
cannot supply polars for the project's recovered CAD profiles. No fixture
validation boolean is added to the actual-profile production cache.

The archive is external to the repository. To retrieve the same inputs,
download `archive_url` from the manifest, verify `archive_sha256`, and select
`NACA0021/<filename>` for each listed file. Portable reference hashes use
LF-normalized text; the archive hash uses its original binary bytes.
