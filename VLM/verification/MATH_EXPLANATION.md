# Mathematical basis of the audit

Each view supplies an N by 2 matrix of projected pixel coordinates for one geometric class. Boxes use left and top inclusive and right and bottom exclusive bounds in the 640 by 480 RGB image. For at least 30 points and a visible region, containment is dimensionless.

\[
c_i = N_i^{-1}\sum_j 1[l_i\le x_j<r_i]\,1[t_i\le y_j<b_i].
\]

The existing fusion module pools aligned positions in metres into 0.01 m cubes with one class vote per view. For M occupied cells assigned to a part, S is an M by 3 Boolean visibility matrix. Visibility counts cameras observing the cell even when their individual votes differ.

\[
m= M^{-1}\sum_j 1[\sum_i S_{ji}\ge2],\quad
P=1[m\ge0.30]\,1[\sum_i 1[c_i\ge0.60]\ge2].
\]

Empty classes have zero support. Unscored views contribute no pass. Thresholds are screening choices. They assume synchronized cameras and a rigid pedestal. With 15 of 30 points inside, c is 0.5 and that view fails. For the shaft, B and C both scored 1.0 and 529 of 727 cells were shared, giving 0.728 rounded to three decimals.
 
```python
return float(((x >= l) & (x < r) & (y >= t) & (y < b)).mean())
multi = float((cells.sum(1) >= 2).mean()) if len(cells) else 0.
```

Completion requires identity I and approvals A for all six supported parts.

\[
C=I\prod_{k=1}^{6}P_k A_k.
\]

A veto overrides approval. Here I is zero, so C remains zero. Future sensitivity studies should vary the region sizes and quantify calibration uncertainty.

