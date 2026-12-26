# Front edges and tangent estimation

For each N by 3 pedestal-frame cloud in metres, restrict the front face to the central 90 percent of the box width and a 12 mm band around its front Y plane. Sort heights above the unchanged lower face. The first gap exceeding 8 mm separates the face from a higher surface under the assumption of dense, continuous visibility. Retain the median of the final five lower samples. Reject inconsistent views with spread above 5 mm.

~~~python
gaps=np.flatnonzero(np.diff(values)>.008)
return float(np.median(values[gaps[0]-4:gaps[0]+1]))
~~~

For observations h in metres use \(H=\mathrm{median}(h_A,h_B,h_C)\) and \(z'=z+(H-H_0)/2\). The drive saddle observations of 98.949, 99.803 and 100.194 mm yield 99.803 mm. A missing strip caused by occlusion can mimic an edge.

For axial coordinate s in metres and tangent candidate b, define \(x=\max(s-b,0)\). The outer contour rises by \(d=R-\sqrt{R^2-x^2}\) from the straight baseline. Invert this relation for positive observed rises above 10 mm. Estimate R by the median and choose b by minimum root mean squared residual on a 1 mm grid. R describes the outer silhouette, not the pipe centreline.

~~~python
x=np.maximum(s-b,0)
radius=np.median((x[curved]**2+rise[curved]**2)/(2*rise[curved]))
error=rise-(radius-np.sqrt(radius**2-x**2))
~~~

Here b is 0.795440 m and the transition ends at 0.480000 m. Subtraction gives a 315.440 mm run. The contour fit RMSE of 0.272 mm is an internal residual. Its reference length error is 4.560 mm. A different bend plane or noncircular silhouette requires another model.
