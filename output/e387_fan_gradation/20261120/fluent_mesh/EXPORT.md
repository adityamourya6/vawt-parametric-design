# E387 mesh transfer to Fluent

The file e387.msh contains the original pilot16 grid in the Fluent legacy ASCII format. It retains 175,775 nodes, 252,226 fluid cells, 425,551 interior faces, 2,354 airfoil wall faces and 96 pressure-far-field faces. Coordinates are in metres. There is one fluid cell zone.

The writer checked the pinned source digest, cell winding, opposing shared-edge orientations, the full boundary marker set and the annulus Euler characteristic. A second export was byte-identical. A serialized face scan checked node and cell ranges and interior versus exterior neighbors for all 428,001 faces. File SHA-256 is `018e564b1d661e2a70ff1b7ca1b810008a0124aeb0b518665b3fa157165ae3e5`.

Generate a copy from the repository root with `python -m aero.e387_fluent_mesh NEW.msh`. A native Fluent mesh check and solver run are pending. [Ansys mesh file specification](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_ug/flu_ug_app_form_case_data.html)

## Independent readback

VTK 9.6.2 reconstructed all 155,352 triangles and 96,874 quadrilaterals with the same cell identities and oriented node cycles as SU2. The ASCII coordinates at all nodes round-trip exactly as double precision. The VTK reader returns float32 coordinates, with maximum absolute component difference 9.535e-7 m and minimum reconstructed cell area 1.594e-11 m2. Both boundary edge sets match the original exactly. All four named zones are present. See readback.json. Native Fluent import and the aerodynamic solve remain pending.
