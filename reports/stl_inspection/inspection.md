# STL inspection

Left in assembly_comparison.png: with stand. Right: without stand. Original files were read without modification.

Both are binary STL files. With stand: 22,498 triangles, 10 connected shells, bounding size 271.805 x 590 x 272.495. Without stand: 25,358 triangles, 12 connected shells, bounding size 270.108 x 410 x 269.505. Vertical direction is Y. Units are unspecified by STL.

Edge checks with 1e-6 coordinate vertex welding found zero boundary edges, zero edges shared by more than two triangles, and zero faces collapsed to fewer than three unique vertices. This does not prove freedom from self-intersection or overlapping solids.

The model has three helical blades and six struts at two levels. The rotor-only export includes three central shells, each approximately 45 units across and 410 units high, with nearly identical bounds. They appear substantially coincident and require a CAD Boolean/assembly inspection. The stand export has one central/stand shell instead.

Blade and strut bounds agree in X/Z across exports; their Y placement differs by approximately 179.99251 units. Horizontal blade slices at five heights have approximate longest spans of 90 to 103 units and transverse extents of 12 to 28 units. These are diagnostic slices, not verified normal airfoil sections. Verify loft section frames and intended chord/thickness before optimization.

Recommended sequence: confirm units, editable CAD source, stationary/rotating interfaces and operating goal; clean duplicate or intersecting geometry; parameterize this helical design separately from the existing straight-blade generator; establish baseline transient 3D aerodynamic performance and startup assessment; screen chord/solidity, pitch and twist; evaluate support losses and structure; validate finalists experimentally.
