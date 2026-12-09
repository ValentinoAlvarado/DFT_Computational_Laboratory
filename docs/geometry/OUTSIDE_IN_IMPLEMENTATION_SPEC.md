# Outside In — Mathematical specification and implementation audit

**Status:** source-derived Thurston guide-strip eversion model implemented; finite-grid immersion and Gauss-map checks are available. The numerical grid gate is not a formal proof between samples.

This specification is based on the supplied shot breakdown and the Geometry Center's 1995–1996 script for *Outside In*. The script describes the construction as guide strips, corrugated connector strips, polar caps, twisting and horizontal ribbons rather than merely showing the final surface.

## Primary visual references

- https://www.math.stonybrook.edu/CDproject/OvUM/cool-links/www.geom.umn.edu/docs/outreach/oi/scene3.html
- https://www.math.stonybrook.edu/CDproject/OvUM/cool-links/www.geom.umn.edu/docs/outreach/oi/scene5.html
- https://www.math.stonybrook.edu/CDproject/OvUM/cool-links/www.geom.umn.edu/docs/outreach/oi/scene6.html
- https://www.math.stonybrook.edu/CDproject/OvUM/cool-links/www.geom.umn.edu/docs/outreach/oi/scene7.html

## Formal mathematical references

- S. Smale, “The Classification of Immersions of Spheres in Euclidean Spaces,” Annals of Mathematics 69(2), 1959. https://webhomes.maths.ed.ac.uk/~v1ranick/papers/smale4.pdf
- F. Apéry, “An Algebraic Halfway Model for the Eversion of the Sphere,” Tohoku Mathematical Journal 44(1), 1992, pp. 103–150. https://doi.org/10.2748/tmj/1178227379
- M. Hirasawa and M. Yamamoto, “Sphere eversion from the viewpoint of generic homotopy,” Topology and its Applications 223, 2017, pp. 13–29. https://doi.org/10.1016/j.topol.2017.02.074

## 1. Shot sequence

The timestamps below are editorial estimates supplied with the analysis, not frame-accurate timings from the original production.

| Sequence | Approximate time | Geometric action | Camera / composition |
|---|---:|---|---|
| Intro | 0:00–0:10 | Establish the scene | Fixed wide shot |
| Circle | 0:10–1:05 | Show the obstruction to turning a planar circle inside out | Frontal / lateral, then diagram |
| Monorail | 1:05–1:40 | Track tangent direction and signed turning | Planar path with moving tangent frame |
| Guides and waves | 1:40–2:25 | Move guide segments, rotate them, corrugate the connectors | Frontal close-up |
| Sphere, guide-strip construction | 2:25–4:15 | Barrel decomposition, cap motion, loops, counter-twists, guide crossings and corrugation | Side and top-down ribbon tracking |
| Eversion phases | 4:15–5:30 | Push the middle through and remove corrugations | Wide 3D view, then hold |

The Geometry Center script supplies additional implementation-critical detail:

1. The sphere is treated as a barrel with polar caps and alternating guide and wavy strips.
2. First move the caps toward and past one another, stopping before a crease.
3. Turn the caps in opposite directions; convert the central loop into end twisting.
4. Push the middle of the guide strip back through the center.
5. Two guide strips intersect at two locations near the central axis.
6. The pole-to-equator fundamental piece is repeated in **16 rotated copies**.
7. Corrugation vanishes at the poles so it can meet the caps smoothly.
8. Horizontal ribbons are shown both from above and from the side; the overhead camera tracks the ribbon so its apparent size stays constant.
9. At the equator, the ribbon twists without moving vertically.
10. The full sequence is: corrugate, push caps through, twist, push the equator through the center, uncorrugate.

This is the construction storyboard. It is not yet an executable formula for the complete immersion.

## 2. Mathematical corrections required before animation

### 2.1 Domain and endpoint maps

The sphere is the two-dimensional manifold

\[
S^2=\{p\in\mathbb R^3:\|p\|=R\},
\]

and is homeomorphic to the boundary of the solid ball, not to the solid ball itself.

Using colatitude \(\theta\in[0,\pi]\) and azimuth \(\phi\in[0,2\pi)\),

\[
X_0(\theta,\phi)=R
\begin{pmatrix}
\sin\theta\cos\phi\\
\sin\theta\sin\phi\\
\cos\theta
\end{pmatrix}.
\]

The opposite-orientation endpoint can be written as

\[
X_1(\theta,\phi)=-X_0(\theta,\phi).
\]

The proposed expression that adds \(\alpha(t)(0,0,1)\) is only a vertical translation. It does not invert a sphere and is not an eversion.

A latitude ribbon at latitude \(\lambda\), measured from the equator, is

\[
R_\lambda(\psi)=R
\begin{pmatrix}
\cos\lambda\cos\psi\\
\cos\lambda\sin\psi\\
\sin\lambda
\end{pmatrix}.
\]

### 2.2 Regular homotopy, not isotopy

A sphere eversion is a smooth regular homotopy

\[
F:S^2\times[0,1]\to\mathbb R^3,\qquad F_t(p)=F(p,t),
\]

such that the pointwise immersion condition is
`rank(dF_t|_p)=2` at every domain point and every time in the closed interval [0, 1]:

\[
\operatorname{rank}(dF_t|_p)=2
\quad\text{for every }p\in S^2,\ t\in[0,1].
\]

Self-intersections are allowed. Rank loss, pinches and creases are not.

The endpoint maps \(X_0\) and \(X_1\) do not specify the path between them. Linear interpolation between the two endpoints is not a valid construction: it collapses the sphere at an intermediate time.

### 2.3 Two different turning invariants

For a regular closed planar curve \(\gamma:S^1\to\mathbb R^2\), the turning number is the degree of its unit tangent map:

\[
\operatorname{rot}(\gamma)=
\frac{1}{2\pi}\Delta\arg\gamma'(s)
=\frac{1}{2\pi}\int_\gamma\kappa\,ds.
\]

The smile-minus-frown rule is a visual way of counting this number. The Whitney–Graustein theorem classifies regular-homotopy classes of immersed closed planar curves by this integer. It does not itself construct a sphere eversion.

For an immersed oriented surface, a rigorous numerical invariant to track is the degree of its Gauss map. If \(n:S^2\to S^2\) is the oriented unit normal map, then

\[
\deg(n)=\frac{1}{4\pi}\int_{S^2} n^*\omega_{S^2}.
\]

The implementation uses the equivalent signed-solid-angle sum over a consistently oriented triangulation. The degree of the Gauss map of the standard sphere is +1 with the chosen orientation. This numerical consistency check is not a substitute for proving that an entire time-dependent surface family remains immersed.

### 2.4 Curvature terminology

For a graph near a non-degenerate critical point:

- bowl / dome: Gaussian curvature \(K>0\);
- saddle: Gaussian curvature \(K<0\);
- parabolic transition: \(K=0\).

A generic non-degenerate saddle is not a zero-Gaussian-curvature point. The labels “bowl”, “dome” and “saddle” describe local height geometry; the formal global invariant must be computed from the oriented immersion / Gauss map.

The standard sphere's normal is radial everywhere, including its equator. Azimuthal normal components arise only after the surface has been deformed.

## 3. Source-derived Thurston model implemented

New module: src/dft_studio/mathematics/thurston_eversion.py

The implementation now encodes the five source stages using vectorized NumPy:

- corrugate: round spherical patch with corrugation amplitude increasing from zero;
- push-through: interpolation from Stage 1 to the two-lobed Stage 2 guide geometry;
- twist: opposed Z/Y rotations in the central construction;
- unpush: interpolation from the twisted Stage 3 configuration to the antipodal guide geometry;
- uncorrugate: fade the guide-wave amplitude to zero.

The default source timing is 0.00 / 0.10 / 0.23 / 0.60 / 0.93 / 1.00. The default number of longitudinal strips is eight per hemisphere (16 rotated copies across the sphere). A monotone time warp can be selected through the existing temporal-function library; the default remains the source's linear phase clock.

The model assembles a closed triangle mesh, estimates surface derivatives by centered finite differences, computes oriented normals, checks the rank-two immersion condition away from coordinate poles, and evaluates the Gauss-map degree by signed spherical triangle areas.

The code is a vectorized mathematical re-expression of the public source construction, not a verbatim source-code copy. It deliberately reports a finite-grid numerical pass rather than a proof of global immersion.

## 4. Implemented differential-geometric primitives

New module: src/dft_studio/mathematics/regular_homotopy.py

It contains:

- sampled-curve turning number from the winding of the unit tangent;
- the eight-shaped guide corrugation displacement
  \[
  h e^{i\alpha(s)}[-\sin(4\pi n s)+2i\sin(2\pi n s)];
  \]
- standard sphere parameterization and analytic partial derivatives;
- latitude-ribbon parameterization;
- rank-two immersion diagnostics based on \(\|X_u\times X_v\|\) and the sine of the angle between derivative columns;
- Gauss-map degree from oriented spherical triangle solid angles.

These are verified building blocks. **They do not yet define a complete sphere-eversion family.** The global guide-strip/cap schedule and its derivative-rank proof remain a separate implementation task.

## 5. Rendering and compute architecture

The source-derived guide-strip evaluator is vectorized in PyTorch and runs on
the configured device:

- PyTorch CUDA: phase interpolation, guide-strip deformation, 16-fold surface
  mapping, finite-difference derivatives, normals, sampled immersion tests,
  Gauss-map degree and endpoint-error checks.
- CPU metadata: triangle connectivity and conversion of vertices/normals to
  NumPy arrays for Manim.
- Manim OpenGL: surface tessellation, materials, guide/ribbon curves and camera
  rasterization. CUDA is a numerical compute backend, not a graphics API.
- NumPy/SciPy: independent array interfaces, interpolation and reference
  tests; ContourPy remains available for scalar-field isolines.

The configured device is strict: CUDA is the production default and a missing
CUDA runtime is an error, not an automatic CPU fallback. CPU is explicit
reference mode through DFT_STUDIO_DEVICE=cpu. The Windows runner sets the
device before importing numerical modules and records the device report in
outputs/OUTSIDE_IN_EVERSION/logs/environment_probe.log.

CI runs the geometry tests in explicit CPU reference mode; the Windows
production launcher defaults to CUDA. A stronger independent CUDA-vs-CPU
parity suite and an adaptive / interval-based continuous immersion certificate
remain desirable. The current finite-grid gate is numerical evidence, not a
formal proof between sampled points.

## 6. Acceptance gates for the eventual eversion scene

A full scene is not accepted until all of the following are true:

1. The source contains an explicit \(F(u,v,t)\), not just endpoint surfaces.
2. Every sampled time and domain point has rank-two differential within declared numerical tolerance.
3. The Gauss-map degree stays at +1 across the homotopy.
4. Self-intersections are detected / visualized but are not mistaken for rank loss.
5. The 16-fold guide construction, polar caps and equatorial ribbon choreography match the chosen source construction.
6. Corrugation amplitude tends smoothly to zero where the guides meet the caps.
7. The side and top-down ribbon cameras are synchronized to the same time parameter.
8. Frame-to-frame surface displacement, normal variation and camera motion are continuous.
9. The render is inspected as video; mathematical tests alone are not artistic approval.

The source-derived model is implemented and its default finite-grid sweep is covered by tests. A final high-resolution render, visual review, and a stronger adaptive / interval-based immersion certificate remain pending. Do not describe the sampled test as a formal proof of rank two over the continuous domain.


## 7. Local render entry point

The Outside In scene is independent of the Fourier film master. Use the
dedicated Windows PowerShell launcher:

Preview (short timeline, medium quality):

```powershell
.\production\scripts\run_outside_in_eversion.ps1 -Preview
```

Full reference-quality render:

```powershell
.\production\scripts\run_outside_in_eversion.ps1
```

The launcher defaults to CUDA compute, Manim OpenGL rasterization and the
Weierstrass time law. Use `-ComputeDevice cpu` only for an explicit CPU
reference run. Use `-Renderer cairo` only as a diagnostic fallback. The Thurston surface evaluator now uses PyTorch on the configured CUDA
compute device; Manim OpenGL performs rasterization. CPU mode remains available
as an explicit reference path, and the runner records the selected device.

All outputs are written under `outputs/OUTSIDE_IN_EVERSION`. The preview must
be visually reviewed before the full render is treated as accepted.
