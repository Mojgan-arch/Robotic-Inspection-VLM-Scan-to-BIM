# Parametric geometry reconstruction – Math Explanation

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../MATH_EXPLANATION.md).

## Constrained analytic solids

All lengths below are in metres. The base frame fixes the axes. For each of $n$ visible lateral samples let $q_i=(u_i,v_i)$ be its projection perpendicular to the cylinder axis. Use YZ for X-axis cylinders and XY for Z-axis cylinders. For a circle centre $c$ and radius $r$, expand $\|q_i-c\|^2=r^2$ to obtain $A_i=[2u_i,2v_i,1]$, $\beta=[c_u,c_v,r^2-c^\top c]^\top$ and $b_i=q_i^\top q_i$. Solve $\min_\beta\|A\beta-b\|_2^2$ for the $n\times3$ matrix, recovering $r=\sqrt{\beta_3+c^\top c}$. For $c=(0.5,0.64)$ and $r=0.3$, the point $(0.8,0.64)$ has zero radial error. Seven iterations retain residuals below the larger of 3 mm and 2.5 times the median. Short arcs can remain ill-conditioned.

~~~python
beta,_,rank,_=np.linalg.lstsq(A[keep],rhs[keep],rcond=None)
center=beta[:2]
r=np.sqrt(beta[2]+center@center)
~~~

Axial bounds use the 0.2 and 99.8 percentiles, refined with median interior disk planes for sufficiently sampled housing ends. The shaft bridges the inferred inner planes. The upper neck includes an assumed 15 mm overlap. For support half-width $h<r$, contact height $z_c-\sqrt{r^2-h^2}$ assumes symmetric seating. With $z_c=0.64$, $h=0.2$ and $r=0.44$, the height is about 0.248 m.

~~~python
contact=c[1]-np.sqrt(r*r-half*half)
~~~

For a centred finite cylinder let $d=(\rho-r,|x_a|-L/2)$, where $\rho$ is radial distance and $x_a$ is the axial coordinate. For a box with full side vector $s$, use $d=|x|-s/2$. The unsigned distance to its boundary is $|\|\max(d,0)\|_2+\min(\max_i d_i,0)|$. The minimum over solids of the same class gives one distance per sample. For a unit-radius cylinder of length two, a point at axial and radial distances two has distance $\sqrt{2}$ m. Compute RMS as $\sqrt{\sum_i e_i^2/n}$. This one-way measure ignores missing surfaces and can reward internal overlaps. The 10 mm source grid and shared camera views preclude an independent physical accuracy claim.
