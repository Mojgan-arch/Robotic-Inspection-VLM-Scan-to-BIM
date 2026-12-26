# Spatial matching mathematics

The observed feature is the midpoint of the front upper edge of the pedestal. Using its center instead would shift the comparison by half its depth. For each of three views the fusion frame obeys \(q=Rp-t\), with a 3 by 3 rotation and 3-vectors in metres. The edge midpoint has zero local coordinates. The nominal bypass heading is pi radians, giving the following horizontal coordinates in metres.

\[
x_i=(19.85,18.2)^T-(R_i^T t_i)_{xy},\qquad d_{ik}=\|x_i-a_k\|_2.
\]

The IFC anchor is the placement applied to local (0, -0.5, 0.16) m. Choose the smallest median distance. Require a worst distance at most 1 m, maximum deviation from the coordinate median at most 0.25 m and a minimum per-view advantage of 2 m. These are engineering screening assumptions for this 7 m pitch layout. A tie yields no identity. For A, (4.1984, 7.6484) against (4.5, 7.5) gives about 0.336 m. The smallest advantage across ABC was 6.949 m.

```python
centers.append([19.85, 18.2] - (offset @ rotation)[:2])
ok = worst <= 1 and gap >= 2 and spread <= .25
```

For local shape checks, translate the aligned N by 3 points to the asset frame and rotate each into its solid frame. Stack signed boundary excesses u in metres. For a cylinder use radial distance minus radius and absolute axial distance from mid-depth minus half-depth. For a box use three absolute centered coordinates minus half-sizes. Distance to the solid surface is

\[
D=\|\max(u,0)\|_2+|\min(\max_j u_j,0)|.
\]

For radial distance 0.35 m at mid-depth and radius 0.30 m, D is 0.05 m, outside the 0.03 m tolerance. Take minimum distance over the assigned solids. Require 30 points and 80 percent in tolerance in at least two views per group.

```python
ratios.append(float(np.mean(err <= .03)) if len(p) >= 30 else None)
```

All scored fractions were 1.0 on selected points. Local alignment removes global translation and does not resolve identity. Internal solid faces, selection bias and occlusion limit this one-sided metric.
