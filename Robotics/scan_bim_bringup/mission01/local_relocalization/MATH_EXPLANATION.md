# Registration mathematics

A timestamped rigid pose maps an N by 3 cloud in metres into scan odometry. With unit quaternion vector v, scalar w and cross product matrix S of v, use
\[
 R=I+2wS+2S^2,\qquad Q=PR^T+\mathbf{1}t^T.
\]
Keep finite ranges between 0.6 and 9 m and world heights above 0.12 m. Let A and B be sets of occupied 10 cm cells. For horizontal shifts of up to three cells along each axis, compare
\[
 s(i,j)=\frac{|A\cap(B+(i,j,0))|}{\min(|A|,|B|)}.
\]
~~~python
scores[i,j]=len(np.intersect1d(ref,cur+i*1000000+j*1000,assume_unique=True))/min(len(ref),len(cur))
~~~
Packing assumes each local axis spans fewer than 1000 cells. A synthetic two-cell east and one-cell south translation of A was recovered with the opposite shift and 0.9997 overlap. Scores are dimensionless and do not estimate probability. Fixed yaw and quantization prevent millimetre decisions. See README for the next evaluation.

## ROS Jazzy callback correction

The callback correction leaves the 50 ms odometry pairing and five-frame sample unchanged. Registration failure produced zero observations, so no overlap score can be inferred.

## Offline planar point-to-plane fit

For a transformed point x, matching reference point q and unit surface normal n in three dimensions, minimize robust normal residuals in metres. The pivot o is the approximate probe body center. The incremental translation is in metres and yaw in radians.

\[
r=n^T(q-x),\quad J=[n_x,n_y,n_y(x_x-o_x)-n_x(x_y-o_y)],\quad w=(1+(r/0.018)^2)^{-1/2}.
\]

~~~python
delta=np.linalg.lstsq(J*w[:,None],res*w,rcond=None)[0]
~~~

Each iteration solves a weighted linear system with three columns using matches within 0.08 m. For an 18 mm residual the row multiplier is 0.707. Segment distance uses the nearest clamped projection of a planar point onto each route edge. The observed 0.4100–0.4144 m adjusted segment range is a sensitivity range, not a confidence interval. Fits assume locally planar static surfaces and small motion corrections.
