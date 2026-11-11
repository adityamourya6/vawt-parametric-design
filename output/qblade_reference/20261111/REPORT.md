# First native QBlade reference comparison

QBlade CE 2.0.9.7b is now running from the user-supplied installation.
A separate straight-blade comparison project was created, executed and
saved and reopened, with the three TSR entries and diagnostic plots retained. This establishes the real external-tool route. The comparison has
not passed method equivalence, rotor refinement or aerodynamic validation.

![External results and convergence evidence](comparison.png)

## Reproducible inputs

The supplied `SANDIA_34_Blade.qpr` was loaded and its blade, airfoils and
full-angle multi-Re polars exported through QBlade. The supplied project
was not overwritten. `vendor_export/SANDIA_34m.bld` preserves the original
export; `MATCHED_STRAIGHT_0021.bld` is a separate comparison fixture.

The straight fixture uses radius 0.04830 m, active height 0.16258 m,
chord 0.02163 m and three blades. Twist and circumferential offset are
zero and the pitch axis is at 25% chord. These dimensions are based on
the earlier independent straight-rotor development case. This is not a
reproduction of the complete Sandia rotor or of a measured experiment.

The polar file is the exact NACA 0021 multi-Re export from the supplied
sample project: 117 incidence rows over −180° to +180°, 11 Re tables from
10,000 to 10,000,000. Its coefficients are reference-tool inputs, not new
measurements and not polars for our recovered CAD profiles.

QBlade settings: wind 3.1 m/s, density 1.225 kg/m³, kinematic viscosity
1.9964e-7 m²/s, 20 height elements, 500 maximum iterations, epsilon 1e-5,
relaxation 0.3. Tip loss and mean AC are off; DMS is on. The viscosity
prescribes diameter Re=1.5e6; it is not a reconstruction of tunnel
pressure/temperature. The sweep covers TSR 2, 2.5 and 3.

`manifest.json` records the executable, library, original sample and saved
project hashes, settings and portable text-export hashes. The adjacent
QBlade CE license identifies the source distribution terms. No executable
or DLL is committed.

## External result and quality check

QBlade reports these values in its exported Cp graph:

| TSR | Reported Cp |
|---|---:|
| 2.0 | 0.389106 |
| 2.5 | 0.520933 |
| 3.0 | 0.444315 |

These numbers are retained as tool output, not accepted performance labels.
Azimuthal induction, streamwise velocity and iteration histories were also
exported for the selected height label 0.006, with 72 samples per curve.
Two of the three iteration curves contain six samples each at the configured
500-iteration ceiling. The remaining curve reaches 39 iterations; a short
iteration count alone does not establish a force-balance residual or
resolution independence.

The azimuthal export's curve labels contain wind speed rather than TSR.
The expected order is the created 2/2.5/3 sweep, but per-curve identity
has not been independently exported. Raw curves therefore retain index
labels, and no individual-TSR residual agreement is claimed from them.

## An important convention difference

Across all exported points, QBlade's plotted induction agrees with

\[
a_{plot}=1-U_{streamwise}/U_\infty
\]

within 4e-8, consistent with text-export precision. Our downstream solver's
induction instead references its local upstream-wake inlet. The two values
cannot be compared directly downstream without converting the reference
velocity. A plotted value near one is not by itself proof of an internal
induction clamp. The iteration-ceiling evidence is separate and explicit.

## Our replay using the identical polar file

An ASCII reader imports the native multi-Re table without extrapolation.
Twelve replay runs cover the three TSRs, two momentum options and two
explicit Re interpolation policies (linear and logarithmic). They use the
same physical rotor dimensions, fluid inputs and polar file. The 36
streamtubes per half correspond to the native graph's 72 azimuth samples.

The continuous model converges numerically at TSR=2:

| Re interpolation | Development Cp |
|---|---:|
| Linear | 0.304644 |
| Logarithmic | 0.306200 |

The other ten replay runs remain incomplete and keep null Cp. These two
converged results remain development diagnostics. The continuous option
omits the empirical high-induction correction, and no rotor-refinement
pass is inferred from this one grid.

Momentum relations, induction acceptance rules, precise polar interpolation,
force/reference conventions and numerical convergence criteria are not yet
matched to QBlade. Thus this is a matched-input comparison, not an exact-method
benchmark pass. In particular, the reported Cp difference is not an accuracy
error against experimental truth and is not used to tune either implementation.

## What this resolves and what remains

The download/UI blocker is resolved. A real QBlade project, raw external
results, full-angle reference tables and a repeatable Python replay now
exist. The comparison confirms that a reference tool can display a Cp
curve despite some cells reaching its iteration limit. It also identifies
the global/local induction normalization needed for the next cell comparison.

Next, export independently identified single-TSR cell histories, match the
documented momentum/interpolation conventions and establish a reference
case that passes iteration and grid checks before calibration or promotion.
Our CAD geometry remains unchanged. Its intended rotation and credible
custom-profile polars are still separate prerequisites for actual-design
evaluation.

All 102 tests pass, including exact source-table node recovery, bounded
lookup, END-terminated graph exports, native iteration evidence and retained
validation gates. Source/project fingerprints are checked as well.

Open `matched_reference.qpr` in QBlade to inspect the saved setup and results.
The Python replay requires a new `python_replay/` destination; preserve this
archive and copy the raw inputs to a new root for another run:

```powershell
python -m aero.compare_qblade NEW_REFERENCE_ROOT
python -m aero.plot_qblade_comparison NEW_REFERENCE_ROOT
python -m unittest discover -s tests
```

Tool documentation: [steady DMS/AC](https://docs.qblade.org/src/user/bem/dms.html),
[blade import/export](https://docs.qblade.org/src/user/blade/blade.html).
