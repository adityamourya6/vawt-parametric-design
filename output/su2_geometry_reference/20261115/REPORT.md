# E387 reference contour recovered

The original NASA TM 4062 Table I contains **distinct design and measured coordinates**, at y/(b/2)=-0.14. All 30 upper and 27 lower entries are now preserved with source PDF/table hashes and visual transcription provenance. Printed precision is five decimal places. No interpolation, smoothing, frame fitting or scaling was applied.

The design trailing-edge ordinates are +0.00083c and -0.00083c (gap 0.00166c). The measured ordinates at this span station are +0.00147c and -0.00098c (gap 0.00245c). A nominal design profile therefore cannot be assumed identical to the measured profile, particularly at the trailing edge. These are reference geometry data, not section polars for our CAD blade.

The preserved SU2 mesh boundary has 824 nodes, X range [0.0001951341, 0.9942394475] and Y range [-0.01509290494, 0.08246881210]. The inspected overlay shows broadly similar contours in nominal coordinates. It does **not** establish exact geometry matching. In particular, axis-aligned X extent alone still cannot establish a chord, incidence or Reynolds-number correction. No CFD input was changed.

Next identify the mesh trailing-edge cap and leading-edge construction from its generating source or an explicit geometric reconstruction; distinguish trimming from uniform scaling. Then compare shape residuals in a declared chord frame, preserving design/measured alternatives and finite table precision. The original tutorial remains a separate diagnostic case until geometry, inflow, moment sign, convergence and mesh/domain checks qualify a matched benchmark.

Verification: source/table hashes, finite ordered coordinates, side counts, endpoint definitions and separate measured/design trailing edges checked; all entries compared visually with the scan; nominal overlay visually inspected. Neither this source recovery nor its tests establishes aerodynamic validation.
