# Fixed-exterior E387 mesh

The original mesh encloses the local change with a loop of 111 original edges. The cavity contains 671 cells. A linearized constrained optimization redistributed 36 interior vertices while preserving all 252226 oriented cells, both physical boundaries and the coordinates of all 251555 exterior cells. Comparing the serialized SU2 mesh against the original verified these conditions. The independent rebuild produced an identical compressed archive.

In the original scoring window the worst adjacent-cell area ratio fell from 11.5113 to 3.8500. The complete corner, topology and first-height checks passed. Every tested cavity or seam edge also satisfied the greater of its original ratio and 4. The next stage uses identical freestream and solver settings to the archived 301-update original-mesh case.
