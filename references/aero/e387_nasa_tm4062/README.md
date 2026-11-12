# E387 measured reference preparation

Original source: [NASA TM 4062, NTRS 19890001471](https://ntrs.nasa.gov/citations/19890001471).
The catalogue identifies this as US Government work with public use permitted.
The original PDF is preserved without repair or modification.

`experimental_near_2deg.csv` transcribes three measured entries from Table B1,
PDF page 96 (printed page 92), runs 9/10/13: Re=200,000, Mach=0.06,
total pressure=15 psi. Each value was visually checked against the original
scanned page, rather than trusted to OCR. Table B2 contains theory and is not
the source of these measurements. No interpolation or angle substitution was
applied. The closest saved entry is at 2.04 degrees, not the CFD's 2.00 degrees.

Before comparison, qualify CFD convergence and reconcile section geometry,
trailing-edge treatment, reference normalization, disturbance/transition
conditions and moment sign. The report describes a modified finite trailing
edge. These reference rows are not a validation verdict, a fitting target or
polars for the actual CAD sections. Their schema deliberately differs from
the production PolarFamily input contract.

Source PDF and data hashes, rights, page and transcription provenance are
recorded in source.json. Temporary inspection images are not part of the
archive. The ongoing solver's physics and acceptance thresholds were unchanged.
