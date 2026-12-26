# Multi-view semantic fusion – Math Explanation

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../MATH_EXPLANATION.md).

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


