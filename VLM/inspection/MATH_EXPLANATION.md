# Inspection geometry and evidence criteria

## Evidence screen

Let $N$ be the count of recorded component voxels and $M$ the count observed in at least two frames. Let $b\in[0,1]^3$ contain compatible box overlap fractions for A, B and C. A component passes this provisional screen if $N>0$, $M/N\ge0.30$ and at least two entries of $b$ reach 0.60. For the shaft, $529/727=0.728$ but only C passes. The screen requests a new view. No inference about unobserved surface area follows.

~~~python
views=[k for k,s in zip("ABC",p["box_coverage_ABC"]) if s>=.6]
ratio=p["multi"]/p["cells"] if p["cells"] else 0
~~~

## Camera and visibility

The pedestal frame uses metres with X right, Y away and Z up. Earlier camera origins are $R p-o$ using a $3\times3$ alignment matrix, camera position and origin offset. The median of known component points defines $t\in\mathbb R^3$. For azimuth $a$ and elevation $h$ in radians the candidate position is $t+1.5d$ m.

~~~python
axis=np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)])
eye=target+1.5*axis
~~~

At zero angles the shaft target $(-0.224,0.431,0.616)$ m gives eye $(-0.224,-1.069,0.616)$ m. For the fixed-height alternative, $z=0.157$ m and horizontal radius $\sqrt{1.5^2-(z-t_z)^2}$ is about 1.428 m. The elevation is approximately -17.8 degrees.

The point matrix has shape $N_{all}\times3$. Rotate relative vectors into right, up and forward axes. For positive depth beyond 0.1 m use a 160 by 120 raster and 87 px focal length, approximately quarter camera resolution. Pixel coordinates are $(80+87x/z,60-87y/z)$ rounded down. Keep component points within 0.02 m of the nearest observed depth per pixel.

~~~python
np.minimum.at(buf,idx,z[valid])
hit=(z[valid]<=buf[idx]+.02)&mask[valid]
~~~

Let $v$ be retained points divided by known component points. Angular novelty $a_*$ is the smallest angle in degrees between the candidate and any prior camera ray from this target. The heuristic score is dimensionless.

~~~python
score=.75*vis+.25*min(angle/45,1)
~~~

For $v=0.9023$ and $a_*=17.6$ degrees, the score is about 0.775. The main shortlist requires $v\ge0.25$ and score within 0.10 of the maximum, capped at three views. The fixed-height branch maximizes the score subject to the same visibility floor. Neither uses a physical reachability model. Missing surfaces may overestimate visibility.
