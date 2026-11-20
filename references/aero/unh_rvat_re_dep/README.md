# UNH-RVAT Reynolds-dependence performance data

Processed performance files from https://github.com/UNH-CORE/RVAT-Re-dep, pinned to the commit recorded in `manifest.json`. They are copied unchanged; SHA-256 hashes are in the manifest. The upstream README and LICENSE are kept as `upstream_*`.

- Citation: Bachant, P. and Wosnik, M. (2016). Effects of Reynolds Number on the Energy Conversion and Near-Wake Dynamics of a High Solidity Vertical-Axis Cross-Flow Turbine. *Energies* 9(2):73. https://doi.org/10.3390/en9020073
- Dataset DOI: https://doi.org/10.6084/m9.figshare.1286960.v5
- License: data and materials CC BY 4.0; code MIT (see `upstream_README.md`).
- Rotor: D = H = 1 m, three NACA 0020 blades, chord 0.14 m. Tow tank, water.
- Cp convention, from upstream `pyrvatrd/processing.py`: `power / (0.5*1000*A*U^3)` with A = D*H; tare torque is added and tare drag subtracted.
- Some rows in `Perf-0.4.csv` have a missing `mean_tow_speed`. Consumers must flag any substitution.

These are measurements of a different turbine, in water. They test evaluator adequacy for straight high-solidity rotors. They are not polars or performance data for this project's helical CAD.
