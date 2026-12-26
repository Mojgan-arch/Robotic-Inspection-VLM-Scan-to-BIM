# Re-entry geometry

Let p be the two-dimensional route position in metres and a the yaw in radians. A straight candidate uses the unit heading u. Distance is measured to the same stored waypoints as the original controller.

\[
u=(\cos a,\sin a),\quad D(r)=\min_i\|p+ru-w_i\|_2.
\]

For an initial distance above 0.40 m and at most 0.43 m, require the episode-specific pose window, the original time and displacement checks, and a sampled inward segment. Search lengths 0.18 through 0.30 m in 0.01 m increments. End at most 0.335 m from a waypoint with no sampled increase over 0.001 m above the initial distance.

~~~python
offsets=[corridor(guide,(x+r*math.cos(a),y+r*math.sin(a))) for r in np.linspace(0,length,cm+1)]
~~~

At (2.834, 5.518) m and 0.639 rad the first candidate ends near (2.978, 5.625) m. It needs at least 1.08 m of observed forward clearance including a 0.90 m margin. Live checks use the smaller of the scan and cloud clearances. For displacement d the forward and lateral components are

\[
s=d_x\cos a+d_y\sin a,\quad e=d_y\cos a-d_x\sin a.
\]

~~~python
along=dx*c+dy*s
~~~

Stop on lateral error over 0.065 m or heading change over 0.15 rad. At 0.075 m/s, 0.18 m nominally takes 2.4 s. Actual travel uses odometry. The limits are engineering assumptions for this scene. See README for the tests and next validation.

## Rejected cloud diagnostics

For an N by 3 cloud in metres, retain finite triples and compute horizontal radius \(r_i=\sqrt{x_i^2+y_i^2}\). The original guard rejects fewer than 500 finite points, fewer than 25 in the forward strip or any horizontal radius below 0.55 m. The point (Ã¢Ë†â€™0.2,0.1,1) m has radius 0.224 m despite its height. This example tests the guard and does not identify the cause of the recorded stop.

~~~python
radius=np.hypot(x,y)
~~~

## Temporal confirmation

In a forward-facing sensor frame, the recorded horizontal distance was
\(\sqrt{(-0.470704)^2+0.131251^2}=0.48866\) m. Exactly one return with \(r<0.55\) m and \(x<-0.46\) m can initiate one stationary hold during the commanded segment. All point count requirements still apply.

~~~python
r=np.hypot(x,y)
near=r<.55
~~~

Require two observed clear frames with \(0<t_1-t_0<t_2-t_0\le350000000\) ns. For example, 100 and 200 ms after the fault qualify. Duplicate timestamps add no evidence. At the observed nominal 10 Hz this allows two updates within the existing time gap limit. A separate 0.45 s wall deadline bounds the observation loop between callbacks. These are simulation assumptions. Zero commands do not guarantee immediate physical rest.

## Compact pair extension

The singleton condition above also admits two nearby returns for a stopped recheck. For a finite rear pair \(P\in\mathbb R^{2\times3}\) in metres, both horizontal radii must be below 0.55 m and both x coordinates below -0.46 m. Define \(d=\|P_1-P_0\|_2\) and \(a_i=\operatorname{atan2}(y_i,-x_i)\) in radians. Require \(0<d\le0.04\) m and \(0<|a_1-a_0|\le\pi/180\). The rear axis avoids angle wrap. Equal bearings are excluded.

~~~python
delta=np.linalg.norm(pair[1]-pair[0])
angles=np.arctan2(pair[:,1],-pair[:,0])
return 0<delta<=.04 and 0<np.ptp(angles)<=math.radians(1)
~~~

The measured pair spans 0.03485 m and 0.820 degrees. These empirical limits qualify a pause only. A persistent obstacle must still terminate the attempt.
