# Projection and evidence checks

Each row of $P\in\mathbb R^{N\times3}$ is $(x,y,z)$ in metres, forward, left and up. With zero distortion and flattened $K\in\mathbb R^{3\times3}$, pixel columns and rows are $u=\lfloor c_x-f_xy/x\rfloor$, $v=\lfloor c_y-f_yz/x\rfloor$. Focal lengths and offsets use pixels. For $(2,0,0)$ and principal point $(320,240)$ the index is $(320,240)$. Half-pixel centres require floor.

~~~python
x,y,z = 2.,0.,0.
u,v = np.floor([320-347.30685*y/x,240-347.30685*z/x]).astype(int)
~~~

For matching times compute $q=N^{-1}\sum_i [|D[v_i,u_i]-x_i|<0.01\,\mathrm{m}]$. B and C have q=1 with maximum absolute difference zero. This measures internal consistency of simulated outputs. A has a 65 ms depth delay and no synchronous score. RGB and cloud timestamps match for all three views. A pixel must lie within the half-open box and satisfy $R>1.3G$ and $G>1.15B$. The threshold is specific to this rendering. Component-wise medians are visible surface statistics, not object centres.

## Normalized visual grounding

Let $b=(l,t,r,d)\in[0,1000]^4$ be the proposed corner coordinates with $l<r$ and $t<d$. The continuous image rectangle in pixels is $(0.64l,0.48t,0.64r,0.48d)$ for these 640 by 480 images. For example $[100,200,600,700]$ becomes $[64,96,384,336]$. The width is 320 pixels and the height is 240 pixels. This is a geometric conversion only. It cannot certify part identity or physical dimensions.

~~~python
x,y,X,Y = [n*s for n,s in zip([100,200,600,700],(.64,.48,.64,.48))]
~~~

The three observations are correlated views of a single simulated scene. Agreement is not an accuracy estimate. No labeled bounding-box reference was used.


## Registration, semantic support and voxel averaging

For a D455 point $p\in\mathbb R^3$ in metres, the stored pose maps it to $w=(I+2sS+2S^2)p+t$. Here $(v,s)$ is the unit quaternion, $S$ is the $3\times3$ cross-product matrix of $v$ and $t$ is in metres. The local point is $q=Rw-o$ with orthonormal rows in $R$ along the front edge, inward and up. Fit the front line $y=mx+b$ with repeated inlier selection at 12 mm. Estimate the top height by the strongest 5 mm height bin and its local median. The front midpoint comes from the robust base extent. This assumes a level base and a roughly aligned scan frame.

For a proposed part $k$ in view $j$, let $P_{jk}$ contain the projected samples assigned by geometry. For each compatible detector rectangle $B$ compute $c_{jk}=\max_B |P_{jk}\cap B|/|P_{jk}|$, using zero for missing evidence. These counts include projected samples with multiplicity. Keep the proposed name if $\max_j c_{jk}\ge0.5$. For the shaft hypothesis the scores are approximately $(0,0,0.8503)$, so only C supports the name. This is coverage, not a probability. A broad box can score highly.

Use $g=\lfloor q/0.01\rfloor\in\mathbb Z^3$ for the 10 mm grid. Average points first per occupied view and then across views with equal weights. For two X samples of 1 mm in A and one of 9 mm in B, the centroid is 5 mm. A strict majority of view votes is required. Ties across cameras yield unknown. Within-camera ties use the first maximal histogram bin.

~~~python
keys=np.floor(points/.01).astype(int)
supported=scores.max(0)>=.50
centroid_mm=np.mean([np.mean([1,1]),np.mean([9])])
~~~

Compare non-base samples above 25 mm in the same C reference grid before and after registration at 30 mm resolution. For occupied cell sets $A,B$, $J=|A\cap B|/|A\cup B|$. Two shared cells out of five give 0.4. Measured values are AB 0.3121 to 0.6199, AC 0.0566 to 0.4902 and BC 0.1399 to 0.6306. Occlusions and discretization affect this internal consistency measure. It is not ground-truth alignment or semantic accuracy.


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
