# Independent E387 section benchmark readiness

The inspected ANSYS Student v241 Fluent directory contains two web files. The ANSYS program tree and current PATH yielded no Fluent or Workbench launcher. A solver launch, license checkout and mesh import remain outstanding.

The Downloads folder contains the 2026 R1 Student installer (23.04 GB). Its ZIP directory lists setup.exe and the 2D double-precision Fluent package. The installer executable was read from the ZIP; only that entry was checked. Unpacking all installation media would take 23.12 GB before installation. C: had 32.33 GB free. Ansys lists 50 GB disk space for Student and calls for an administrator install after extraction. [Ansys Student requirements and installation](https://www.ansys.com/en-in/academic/students/ansys-student)

## Case to transfer once Fluent is available

Use the original pilot16 mesh with 175775 nodes and 252226 cells. Its archived copy, solver configuration and printed references are under output/e387_fresh_convergence/20261118/continuous301/run. The JSON receipt identifies all inputs by hash. Verify the two boundary zones, wall and farfield, the 2D unit depth, cell count, and length scale after import. Fluent import has not been tested.

The SU2 comparison state uses Mach 0.06, incidence 2.04 degrees, a 1 m reference chord and 1 square metre reference area. Printed freestream speed is 20.4178 m/s, density 0.175268 kg/m3 and dynamic viscosity 1.7893e-05 Pa s. These reproduce Re = 199999.27, allowing for printed precision. Use the matching scaled freestream static pressure of 14497.4 Pa absolute and temperature 288.15 K for a like-for-like ideal-gas comparison. Record the pressure reference if Fluent uses gauge values. A default atmospheric density with these dimensions and speed would change Reynolds number.

Record inlet turbulence intensity as 0.06 percent (SU2 fraction 0.0006), viscosity ratio 1, adiabatic no-slip wall and quarter-chord moment origin. Check the transition and SST formulation equivalence in the running solver. Export pressure and viscous drag separately, total lift, pitching moment, wall skin friction and per-equation histories. Confirm axes and moment sign before comparing with the measured point.

NASA TM 4062, Table B1 at 2.04 degrees gives CL 0.574, CD 0.0118 and CM -0.0794. This is an independent reference for the E387 airfoil. Establish force stationarity, mesh/domain sensitivity, inflow matching and experimental uncertainty before using agreement as validation. The VAWT sections need their own polar coverage.
