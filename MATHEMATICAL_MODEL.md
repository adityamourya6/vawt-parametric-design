# Mathematical model and CAD generation workflow

[Complete supported-model verification](output/supported_direct_study/summary1109/VERIFICATION.md) now covers all ten accepted direct-G1 designs: the existing rotation and support equations regenerate valid native multibody rotors with recorded contact, nonoverlap, coverage and full-model radial checks. Overall height is 560 mm including the preserved shaft extension; blade height remains 410 mm.

The [complete eleven-design direct-surface evaluation](output/direct_surface_studies/directg1rest1109/VERIFICATION.md) extends the corrected construction to all frozen study inputs: all eleven pass construction and recorded shape/smoothness checks; ten also pass the fixed envelope. C07 is retained as outside the radius constraint. This remains a finite single-blade study.

The latest [tangency-preserving direct-surface verification](output/direct_surface_studies/directg1repeat1109/VERIFICATION.md) resolves the tested C03/default pair's section-smoothness and finished-surface problems without loosening checks. It adds an explicit join-handle projection and direct surface construction. It is a separate Python-regenerated/imported-solid backend; the historical guided-loft geometry below remains available and reproducible.

The [November 9 illustrated experimental report](output/parametric_model_report/20261109/REPORT.md) adds explicit intermediate-section equations, matched curve directions and finished-body position/normal checks. Its nine-section surfaces differ from the historical three-profile loft described below; all eleven native attempts build but fail the new fidelity gate. The historical verified baseline remains unchanged.

This document describes the implemented helical rotor generator on
`experiment/helical-design-controls`, including the supported 2-, 3- and 4-blade
nonlinear candidates verified through commit `5712004`. Equations define the
intended geometry; native CAD and sampled checks establish the documented
implementation accuracy. Being inside the input bounds does not establish
CAD feasibility, structural strength or aerodynamic performance.

## 1. Coordinates, units and notation

- The shaft is the global **Y axis**. The blade extends from Y=0 to Y=H.
- X and Z form the rotor cross-section plane.
- Positive angular phase is measured from +X toward +Z:
  $\theta=\operatorname{atan2}(Z,X)$.
- Lengths in design files and this document are millimetres. Numeric
  SOLIDWORKS API coordinates use metres: $p_{\rm API}=p_{\rm mm}/1000$.
- Stored angles are degrees. Trigonometric functions use radians:
  $\vartheta=\pi\theta/180$.
- Normalized blade height is $s=Y/H$, with $0\le s\le1$.

Vectors below are column vectors. Some Python functions use row vectors and
therefore store the transpose of the displayed rotation matrix.

## 2. Independent design parameters

Only the following six quantities are independent design controls. Their
definitions and approved preliminary ranges come from
[approved_parameter_bounds.json](designs/approved_parameter_bounds.json).

| JSON parameter | Symbol | Meaning | Original baseline | Allowed input |
| --- | --- | --- | ---: | --- |
| `guide_radius_mm` | R | Radius of the sharp-corner guide about Y | 127.5 mm | 110 to 130 mm |
| `total_twist_deg` | $\Phi$ | Bottom angle minus top angle | 123 degrees | 90 to 150 degrees |
| `twist_distribution` | a | Quadratic redistribution of twist along height | 0 | -0.4 to 0.4 |
| `chord_scale` | $\lambda$ | Uniform scale applied to each recovered outline | 1 | 0.8 to 1.2 |
| `thickness_ratio_multiplier` | $k_t$ | Multiplier of each input profile's thickness/chord ratio | 1 | 0.8 to 1.2 |
| `blade_count` | N | Number of equally spaced blades | 3 | Integer 2, 3 or 4 |

These bounds are a search domain, not a certified feasible domain. Some
previous trials inside them failed native loft creation or the radial limit.
All numeric inputs must be finite; Boolean values are rejected as numbers.
Blade count must be an integer, so `3.0` is not accepted as `blade_count`.

### Fixed values and metadata

| Field or reference | Value | Role |
| --- | ---: | --- |
| `height_mm` | H=410 mm | Fixed blade height |
| `top_global_angle_deg` | $\theta_t=75$ degrees | Fixed upper guide phase |
| `outer_radius_limit_mm` | $R_{\max}=137.9674914715258$ mm | Fixed acceptance constraint, not a shape control |
| Section fractions | $s_i\in\{0,1/2,1\}$ | Bottom, middle and top profile planes |
| Local profile rotation offset | $\beta=0$ | Internal placement setting; not an approved independent control |
| `schema_version` | 1 | Input format version |
| `name` | Nonempty text | Design label; has no geometric equation |

The fixed outer limit adopts the default blade's recorded conservative
enclosure, including its numerical guard. It is not the guide radius or an
exact measured physical tip radius. See
[helical_envelope_default.json](designs/helical_envelope_default.json).

## 3. Twist law, guide and dependent pitch

The angle at normalized height s is

$$
\boxed{\theta(s)=\theta_t+\Phi\,[1-s-a\,s(1-s)]}.
$$

Consequently,

$$
\theta(0)=\theta_t+\Phi,\qquad
\theta(1)=\theta_t,\qquad
\theta(1/2)=\theta_t+\Phi\left(\frac12-\frac a4\right).
$$

Changing a preserves both endpoint angles and the total twist. Positive a
concentrates angular change toward the bottom; negative a toward the top.
The signed twist from bottom to top is $-\Phi$; this explains the negative
signed-Phi convention in earlier proposal descriptions.

$$
\frac{d\theta}{ds}=-\Phi[1+a(1-2s)],\qquad
\frac{d\theta}{dY}=-\frac{\Phi}{H}[1+a(1-2s)].
$$

For the approved inputs, $\Phi>0$ and $|a|\le0.4$, so
$1+a(1-2s)\ge1-|a|\ge0.6$. The angle decreases monotonically upward.

The guide position is

$$
\boxed{\mathbf G(s)=
\begin{bmatrix}R\cos\vartheta(s)\\Hs\\R\sin\vartheta(s)\end{bmatrix}},
\qquad \sqrt{G_X^2+G_Z^2}=R.
$$

The number of guide turns in magnitude and the mean pitch are

$$
n_{\rm turns}=\frac{\Phi}{360},\qquad
P_{\rm mean}=\frac{360H}{\Phi}.
$$

For a=0 this is a constant-pitch helix. For a nonzero, its local
angular-rate-equivalent pitch magnitude is

$$
\boxed{P_{\rm local}(s)=
\frac{360}{|d\theta/dY|}
=\frac{360H}{\Phi\,|1+a(1-2s)|}}.
$$

`helix_pitch_mm` is therefore null for nonzero a; `mean_pitch_mm` and local
pitch values at s=0, 0.5 and 1 are recorded separately. None is an independent
input. Implementations: [profile_placement.py](profile_placement.py),
[helical_design.py](helical_design.py), [helical_twist.py](helical_twist.py).

### Native guide construction

For a=0 the builder retains the original native helix construction. For nonzero
a it creates a native 3D spline through 101 dependent analytic guide points:

$$
f_j=\tfrac12[1-\cos(\pi j/100)],\qquad
s_j=1-f_j,\qquad
\mathbf g_j=\mathbf G(s_j),\quad j=0,\ldots,100.
$$

These Chebyshev-Lobatto fractions concentrate nodes near the ends. They are not
101 new design variables. The CAD spline interpolates these nodes but need not
equal the analytic law between them. It is checked at 1001 native curve
parameters and at all three section anchors. The comparison uses
$s=Y_{\rm native}/H$, not an assumption that the native spline parameter equals s.
The sampled coordinate and anchor tolerance is $10^{-4}$ mm.

The direct native equation-curve trial exceeded that tolerance and is not the
production nonlinear path. See [native_twist_guide.py](tools/native_twist_guide.py).

## 4. Recovered profiles, chord scaling and thickness

The generator starts from three distinct recovered profiles: Sketch9 at s=0,
Sketch7 at s=0.5 and Sketch4 at s=1. Each originally contains two circular arcs
(R100 and R170) and a native cubic joining spline. Their exact coefficients
and arc definitions come from
[source_sketches](reports/helical_baseline/source_sketches).
Equal nominal dimensions do not make the three profiles identical.
The [native coefficient file](reports/helical_baseline/source_sketches/native_construction_details.json)
and [recovered local profiles](output/profile_placement/profiles_local.json)
supply the actual knots, poles, weights and arc intervals; they are essential
reference inputs in addition to the six design controls.
During recovery, source DXF plane coordinates map to world coordinates as
$\mathbf P_{\rm src}=(x_{\rm DXF},Hs_i,-y_{\rm DXF})^T$. Local coordinates are
obtained by projecting away the measured shared sharp anchor:

$$
\mathbf q_i=
\begin{bmatrix}\mathbf e_{r,0}^T\\\mathbf e_{t,0}^T\end{bmatrix}
(\mathbf P_{\rm src}-\mathbf G_{{\rm src},i}),
$$

where the subscript 0 denotes the original baseline frame. Native joining-spline
coefficients replace the DXF joining splines; source round-trip checks validate
that common coordinate interpretation.

Each local profile point $\mathbf q=(q_r,q_t)^T$ is measured from the shared
sharp corner of the arcs. A circular segment is represented by

$$
\mathbf q(\gamma)=\mathbf c+r
\begin{bmatrix}\cos\gamma\\\sin\gamma\end{bmatrix},
$$

over its recovered signed angular interval. A rational spline is represented by

$$
\mathbf q(u)=
\frac{\sum_j N_{j,p}(u)w_j\mathbf Q_j}
     {\sum_j N_{j,p}(u)w_j},
$$

where $N_{j,p}$ are B-spline basis functions defined by the stored degree p
and knot vector, $\mathbf Q_j$ are control points and $w_j$ are weights.
Recovered joining splines have degree 3 and unit weights.
For completeness, the B-spline basis uses the Cox-de Boor recurrence on knots
$u_j$, with zero-denominator terms treated as zero:

$$
N_{j,0}(u)=\begin{cases}1&u_j\le u<u_{j+1}\\0&\text{otherwise},\end{cases}
$$

$$
N_{j,p}(u)=\frac{u-u_j}{u_{j+p}-u_j}N_{j,p-1}(u)
+\frac{u_{j+p+1}-u}{u_{j+p+1}-u_{j+1}}N_{j+1,p-1}(u).
$$

At the final clamped endpoint, the usual endpoint value is used. The native
joining splines have five control points at the bottom/top and six in the middle.

### Fixed chord frame of each source profile

For profile i, the code finds its farthest baseline boundary point from the
sharp anchor, considering arc extrema and spline knot-span stationary points:

$$
\mathbf q_i^*\in\operatorname*{arg\,max}_{\mathbf q\in\partial\Omega_{i,0}}
\|\mathbf q\|,\qquad
\mathbf d_i=\frac{\mathbf q_i^*}{\|\mathbf q_i^*\|},\qquad
\mathbf n_i=\begin{bmatrix}-d_{i,2}\\d_{i,1}\end{bmatrix}.
$$

This chord frame is fixed from the original profile before deformation.
The recovered farthest-point distances $\|\mathbf q_i^*\|$ are approximately
102.918529001 mm at the bottom, 98.007533906 mm in the middle, and
101.113350908 mm at the top. These define the frame's reference directions;
the chordwise extent used for t/c is defined below.
On a rational knot span written as $\mathbf q=(x/w,y/w)$, candidates include
the span endpoints and real roots inside the span of

$$
\frac{d(x^2+y^2)}{du}\,w-2(x^2+y^2)\frac{dw}{du}=0.
$$

Write $\xi=\mathbf q\cdot\mathbf d_i$ and
$\eta=\mathbf q\cdot\mathbf n_i$. The deformation is

$$
\boxed{\mathbf q'=\lambda
\left[(\mathbf q\cdot\mathbf d_i)\mathbf d_i
+k_t(\mathbf q\cdot\mathbf n_i)\mathbf n_i\right]
=\lambda(\mathbf d_i\mathbf d_i^T+k_t\mathbf n_i\mathbf n_i^T)\mathbf q}.
$$

Thus $\xi'=\lambda\xi$, $\eta'=\lambda k_t\eta$, and the sharp anchor remains
at the local origin. Define chordwise extent and maximum thickness in this
frame by

$$
c_{i,0}=\max\xi-\min\xi,\qquad
t_{i,0}=\max_{\xi}[\eta_+(\xi)-\eta_-(\xi)].
$$

The mapped input curves satisfy

$$
\boxed{c_i=\lambda c_{i,0},\qquad
t_i=\lambda k_t t_{i,0},\qquad
(t/c)_i=k_t(t/c)_{i,0}}.
$$

Signed camber relative to the same chord line also scales by $\lambda k_t$.
This is not a camber-preserving thickness adjustment. The equations apply to
the three input profiles; the same t/c multiplier is not guaranteed at every
interior slice of the finished native loft.

The historical **98 mm** dimension is a sharp-corner-to-middle-spline-fit-point
distance. It is not substituted for $c_{i,0}$ without a matching chord definition.

For $k_t=1$, uniform scaling preserves circular arcs and scales their centres
and radii by $\lambda$. For $k_t\ne1$, those arcs generally become elliptical
segments. The implementation converts them to exact rational quadratic spans
before applying the affine map to their control points, retaining their weights.
For a span with angular endpoints $\gamma_0,\gamma_1$ and
$\delta=\gamma_1-\gamma_0$, with $|\delta|\le90$ degrees:

$$
w_0=w_2=1,\quad w_1=\cos(\delta/2),\quad
\mathbf Q_1=\mathbf c+\frac r{w_1}
\begin{bmatrix}\cos[(\gamma_0+\gamma_1)/2]\\\sin[(\gamma_0+\gamma_1)/2]\end{bmatrix},
$$

with $\mathbf Q_0,\mathbf Q_2$ at the arc endpoints. All angular arguments here
are converted to radians when evaluated. See [helical_thickness.py](helical_thickness.py).

## 5. Placing sections and generating the blade solid

At any s, define the horizontal radial and tangential unit vectors

$$
\mathbf e_r(s)=(\cos\vartheta,0,\sin\vartheta)^T,\qquad
\mathbf e_t(s)=(-\sin\vartheta,0,\cos\vartheta)^T.
$$

The placed point at section $s_i$ is

$$
\boxed{\mathbf P_i(u)=\mathbf G(s_i)
+q'_{i,r}(u)\mathbf e_r(s_i)+q'_{i,t}(u)\mathbf e_t(s_i)}.
$$

The internal optional local rotation would apply the 2D rotation
$Q_\beta=\left[\begin{smallmatrix}\cos\beta&-\sin\beta\\\sin\beta&\cos\beta\end{smallmatrix}\right]$
to $\mathbf q'$ first. The approved generator keeps $\beta=0$.
The section planes are horizontal, normal to Y; they are not normal to the
guide tangent.

The builder creates fresh native sketches at Y=0, 205 and 410 mm. It passes
them to a SOLIDWORKS guided loft, ordered top, middle, bottom, with the guide
through their sharp corners. Three recovered connector chains identify the
sharp guide corner and the two arc/spline joins. Their local landmarks undergo
the same profile deformation and placement as the sketches.

The final blade is **not** generated by linearly interpolating the three
profiles. The native CAD kernel chooses a guided loft representation. Its
exported patches have the rational surface form

$$
\mathbf S(u,v)=
\frac{\sum_j\sum_k N_{j,p}(u)M_{k,q}(v)w_{jk}\mathbf P_{jk}}
     {\sum_j\sum_k N_{j,p}(u)M_{k,q}(v)w_{jk}}.
$$

The kernel determines these surface poles, knots and weights; the six design
inputs do not directly specify them. They can be recovered from the IGES
export for evaluation and conservative bounding. See
[run_native_loft.py](tools/run_native_loft.py).

## 6. Blade count and rotor replication

For blade $b=0,\ldots,N-1$, its dependent angular offset is

$$
\alpha_b=\frac{360b}{N},\qquad \Delta\alpha=\frac{360}{N}.
$$

Using the project's positive-phase convention, let $\widehat\alpha_b$ be this
angle in radians. A column-vector rotation is

$$
Q_Y(\alpha_b)=
\begin{bmatrix}
\cos\widehat\alpha_b&0&-\sin\widehat\alpha_b\\
0&1&0\\
\sin\widehat\alpha_b&0&\cos\widehat\alpha_b
\end{bmatrix},\qquad
\mathbf P_b=Q_Y(\alpha_b)\mathbf P_0.
$$

It preserves height, distances, volume and radius about Y. The rotor builder
copies the fingerprint-verified source blade body and applies these rigid
transforms. It checks 100 corresponding underlying-surface samples per blade,
native body faults, and every pair's minimum distance and Boolean intersection.
Spacing is 180, 120 or 90 degrees for N=2, 3 or 4. See
[build_helical_rotor.py](tools/build_helical_rotor.py).

## 7. Shaft, hubs and dependent support arms

The central shaft/hub solid is copied from a fingerprinted native reference
inspection part. It is **not regenerated from a simplified cylinder equation**.
The inspection copy is rolled forward and rebuilt; the preserved original is
not saved or changed. Exact reference-body geometry remains an input dependency.

Recovered reference dimensions include shaft OD30, main bore diameter15 away
from hubs, hub OD45 with 18 mm axial extent, and hub Y intervals [47,65] and
[347,365] mm. The lower extension reaches Y=-150 mm, so the complete rotor-part
axial extent is 560 mm even though blade height H is 410 mm. Local bores and
the extension have additional native geometry; these dimensions alone do not
fully define the copied solid. The stationary base is not included in this
generated supported rotor.

### Arm station and heading equations

The recovered section inputs are in
[section.json](output/helical_supports/referenceaudit/section.json):

$$
y_L=59.86123084621727\ {\rm mm},\qquad y_U=y_L+300\ {\rm mm},
$$

$$
A_e=15\ {\rm mm},\quad B_e=4\ {\rm mm},\quad
d=3.349509482351465\ {\rm mm},\quad
\delta_h=-20.041630746134658\ {\rm degrees}.
$$

$A_e,B_e$ are ellipse semiaxes; d is the tangential offset. For station
$j\in\{L,U\}$ and angular-copy index b:

$$
\boxed{\psi_{j,b}=\theta(y_j/H)+\delta_h+\alpha_b}.
$$

Each heading is evaluated at its own station. The separation is

$$
\psi_{L,b}-\psi_{U,b}
=\Phi(s_U-s_L)[1+a(1-s_L-s_U)].
$$

For the original constant-pitch baseline this equals 90 degrees. It is generally
different after changing total twist or its distribution.

Define $\mathbf r=(\cos\psi,0,\sin\psi)^T$ and
$\mathbf t=(-\sin\psi,0,\cos\psi)^T$, evaluating trigonometry in radians.
The original native sketch centre lies at

$$
\mathbf C_{\rm sketch}=y_j\mathbf e_Y+63\mathbf r+d\mathbf t.
$$

The generator uses the same extrusion line and section shape, starting a
temporary blank inside the hub:

$$
\mathbf C_0=y_j\mathbf e_Y+d\mathbf t,
$$

$$
\mathbf E(\gamma)=\mathbf C_0+A_e\cos\gamma\,\mathbf t
-B_e\sin\gamma\,\mathbf e_Y,\qquad 0\le\gamma<2\pi,
$$

$$
\mathcal A_{\rm blank}=
\{\mathbf C_0+u\mathbf t+v\mathbf e_Y+\ell\mathbf r:
(u/A_e)^2+(v/B_e)^2\le1,\ 0\le\ell\le170\ {\rm mm}\}.
$$

The 170 mm blank length is a construction aid, not the finished arm length or
a new design control. Actual terminations are determined by native Boolean
cuts against the central solid $\mathcal C$ and target blade $\mathcal B$:

$$
\mathcal A_{\rm finished}=
\operatorname{HubConnectedComponent}
\left[(\mathcal A_{\rm blank}\setminus\mathcal C)\setminus\mathcal B\right].
$$

The implementation requires exactly one intersected blade and exactly one
hub-connected retained component. It discards the small bore remnant and the
outboard remainder. Its initial bore-remnant filter uses an approximate body-box
radius greater than 30 mm; that filter is not the final envelope proof.
Both intended contacts must have native minimum gap below $10^{-6}$ mm, no
positive-volume intersection, and a temporary union forming one zero-fault solid.
See [build_helical_supports.py](tools/build_helical_supports.py).

There are N blades, 2N arms and one central body:

$$
n_{\rm solids}=3N+1,\qquad
n_{\rm pairs}=\frac{(3N+1)(3N)}2,\qquad
n_{\rm intended\ contacts}=4N.
$$

This gives 7/10/13 solids and 21/45/78 tested body pairs for N=2/3/4.
The deliverables retain separate bodies; temporary interface unions do not
make the saved rotor a single fused solid.

## 8. Outer-radius constraint and conservative clearance

The actual radial requirement concerns every point of the full generated rotor:

$$
\sup_{\mathbf p\in\mathcal R}\sqrt{p_X^2+p_Z^2}\le R_{\max}.
$$

It cannot be checked by testing R alone, because the profile extends away from
its guide anchor. For positive-weight rational blade surface patches, the
surface lies in the convex hull of its Cartesian poles. Therefore

$$
\rho(\mathbf S(u,v))\le\max_{j,k}\sqrt{P_{jk,X}^2+P_{jk,Z}^2}.
$$

Knot insertion preserves the surface while tightening this bound. The screen
defaults to three refinement rounds, extending to five if needed;
`--min-refinements 4` or `5` can request a tighter initial bound without changing
the surface or radius limit. The 2026-11-05 sweep starts at four rounds to leave
room for the downstream transform guard. The screen adds a
$10^{-7}$ mm guard. This requires the supported full clamped parameter domains,
positive weights, and valid closed blade with the checked horizontal end caps.

If L is a sampled lower radius and U the guarded conservative upper radius:

- Accept radially when $U\le R_{\max}$.
- Reject as outside when $L-10^{-7}\ {\rm mm}>R_{\max}$.
- Otherwise report inconclusive, rather than accepting a coarse sample.

Rigid blade rotations preserve this enclosure; the rotor stage adds a further
$10^{-6}$ mm transform guard. For an arm or central body, native extreme-point
queries give maximum absolute projections $m_r,m_t$ along two orthogonal
horizontal axes. A conservative enclosure is

$$
U_{\rm support}=\sqrt{m_r^2+m_t^2}+10^{-6}\ {\rm mm}.
$$

The supported rotor upper radius and conservative clearance are

$$
U_{\rm rotor}=\max(U_{\rm replicated\ blades},U_{\rm central},U_{\rm arms}),
\qquad C_{\rm radial}=R_{\max}-U_{\rm rotor}.
$$

This is clearance to the fixed mathematical envelope, not a specified clearance
to a physical casing. See [screen_helical_envelope.py](tools/screen_helical_envelope.py).

## 9. Sampled joint-coverage equations

The expected planar footprint of each arm end is

$$
A_0=\pi A_eB_e=60\pi=188.495559215\ {\rm mm}^2.
$$

For each end-face mesh triangle with vertices $\mathbf p_0,\mathbf p_1,\mathbf p_2$,
define its vector area and projection onto the plane normal to the arm:

$$
\mathbf a_f=\tfrac12[(\mathbf p_1-\mathbf p_0)\times(\mathbf p_2-\mathbf p_0)],
\qquad A_{\rm projected}=\sum_f|\mathbf a_f\cdot\mathbf r|.
$$

Two native refinements use chord/plane tolerances 0.005 and 0.001 mm, with
maximum facet widths 3 and 1.5 mm. Their projected areas $A_c,A_f$ define

$$
f_{\rm coverage}=A_f/A_0,\qquad
e_{\rm refinement}=|A_f-A_c|/A_0.
$$

For each of 101 selected fine-mesh triangle centroids, the native arm face
supplies a closest point $\mathbf p_k$. Its contact residual is

$$
d_k=\min_{\mathbf q\in\partial\mathcal T}\|\mathbf p_k-\mathbf q\|,
$$

using the intended target's supported native face types: cylindrical hub or
spline blade. The sampled coverage gate requires

$$
|f_{\rm coverage}-1|\le10^{-3},\qquad
e_{\rm refinement}\le10^{-3},\qquad
\max_k d_k\le10^{-4}\ {\rm mm}.
$$

The native union and nonintersection checks remain separate prerequisites.
The slight deficit from 100% is a mesh estimate, not a measured physical gap.
Finite samples and integrated projected area do not prove exact continuous
coverage or structural bonding. See [check_support_coverage.py](tools/check_support_coverage.py).

## 10. How a design becomes a saved rotor

```mermaid
flowchart TD
    A[Validate six design controls and fixed constraints] --> B[Recover and deform three reference profiles]
    B --> C[Place sections and construct twist guide]
    C --> D[Create native guided blade loft]
    D --> E[Verify blade geometry and conservative radius]
    E --> F[Rotate N exact blade body copies]
    F --> G[Derive both arm stations and trim to actual solids]
    G --> H[Check supported rotor bodies, contacts and envelope]
    H --> I[Assess sampled joint coverage and archive evidence]
```

1. **Validate the input JSON.** Enforce the six fields, fixed dimensions,
   approved input ranges and fixed outer limit. Derive pitch, section angles
   and blade spacing; do not accept them as independent inputs.
2. **Recover and deform the source profiles.** Load native spline coefficients
   and recovered arcs; apply chord scaling and chord-normal thickness mapping.
3. **Create fresh native sketches and guide.** Place the three profiles, convert
   millimetres to API metres, and use the baseline helix or nonlinear spline path.
4. **Build one native guided loft.** Apply transformed connector landmarks,
   rebuild, check the solid and save the part and IGES export.
5. **Verify the source blade and envelope.** Compare native curves to intended
   profiles, check connectors and guide, verify thickness evidence, and bound
   the complete blade radius. Record a typed acceptance or rejection and hashes.
6. **Replicate blades.** Verify source fingerprints and matching continuous
   parameters; rotate exact body copies by $360b/N$ into a fresh part.
7. **Generate supports.** Import the preserved central body and regenerate both
   arm levels independently from their station-dependent headings and actual
   target surfaces. Check all bodies, contacts, pairs and radial enclosures.
8. **Assess joint coverage.** Export read-only native meshes and contact samples;
   save their separate coverage decision, CSVs and compressed mesh arrays.

Each stage uses a new alphanumeric run name to preserve earlier evidence.
The rotor and support parts contain static imported bodies; changing a source
design does not automatically update previously saved downstream parts.
They must be regenerated in this order. Source fingerprints prevent accidental
reuse of changed files, and a requested shape must match its source blade.

Example for a new three-blade nonlinear candidate in a running SOLIDWORKS session:

```powershell
python tools/run_native_loft.py --build-loft myblade --design designs/helical_nonlinear_candidate.json
python tools/screen_helical_envelope.py myblade
python tools/verify_helical_candidate.py myblade
python tools/build_helical_rotor.py myblade myrotor --count 3
python tools/build_helical_supports.py myrotor mysupported
python tools/check_support_coverage.py mysupported
```

The commands must pass in order; stop on a failed gate. Close idle source parts
sharing a filename if SOLIDWORKS cannot open the exact requested part. The
single-blade builder remains a component builder: blade count takes geometric
effect at the separate rotor stage.

Selected implementation tolerances are numerical checks, not new shape inputs:

| Check | Criterion |
| --- | --- |
| Native profile-curve sample error | At most $10^{-7}$ mm |
| Transformed loft connector error | At most $10^{-5}$ mm |
| Native guide sample and anchor error | At most $10^{-4}$ mm |
| Thickness-map sampled chord error | At most $10^{-7}$ mm |
| Thickness-map sampled t/c error | At most $10^{-8}$ |
| Rigid blade-copy sample error | At most $10^{-6}$ mm |
| Retained support contact gap | Below $10^{-6}$ mm |
| Native solid checks | Rebuild succeeds; expected body count; zero reported faults |
| Pairwise intersections | No positive-volume intersections between separate supported bodies |

Profile thickness checks sample 501 points per curve and 501 chordwise
stations. Changed-thickness profiles also check 101 native points on each of
their three spline segments. These finite checks do not establish a continuous
global error bound.

## 11. Worked current candidate and verified scope

The current combined candidate has

$$
R=125\ {\rm mm},\quad\Phi=120\ {\rm degrees},\quad a=0.1,\quad
\lambda=1.02,\quad k_t=1.02.
$$

Its twist equation and dependent quantities are

$$
\theta(s)=195-132s+12s^2\ {\rm degrees},\qquad
\theta(0,1/2,1)=(195,132,75)\ {\rm degrees},
$$

$$
P_{\rm mean}=1230\ {\rm mm},\qquad
P_{\rm local}(0,1/2,1)\approx(1118.1818,1230,1366.6667)\ {\rm mm}.
$$

Each input profile's chord is multiplied by 1.02, its normal thickness by
$1.02\times1.02=1.0404$, and its t/c by 1.02. The first arm pair has headings
155.941775501 and 68.345111980 degrees, separated by 87.596663521 degrees.

Supported versions at N=2, 3 and 4 pass their recorded native gates. Their
guarded upper radius is 137.160436854 mm, leaving approximately 0.807054618 mm
conservative radial clearance. All 36 intended interfaces pass the separate
sampled coverage assessment using 3,636 native contact samples. Detailed inputs,
native files, checks and limitations are in
[the support verification report](output/helical_supports/VERIFICATION.md).

For the original parameter values, the ordinary a=0 helix path retains the
strict original blade reproduction.
Forcing the nonlinear spline representation at a=0 changes sampled loft
geometry by approximately 0.006 mm and fails strict reproduction criteria.
The implementation therefore does not claim exact continuity to the original
loft when switching guide representations near a=0.

The supported candidates modify the support geometry on an experimental branch;
they do not replace the preserved native baseline. Native solid validity,
sampled guide/profile/contact accuracy, conservative radial acceptance and
sampled coverage do not establish structural strength, physical performance
or CFD validity. A unified rotor export, fluid domain and validated CFD mesh
have not yet been generated. Wind speed, angular velocity, tip-speed ratio,
materials and aerodynamic coefficients are not current CAD design controls.
