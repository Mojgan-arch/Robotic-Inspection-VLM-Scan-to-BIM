# Mission geometry and estimation

The test rise is \(6(0.10)=0.60\) m and the ramp slope is \(\arctan(0.60/3)=11.31^\circ\). Nominal swing exceeds one riser by 0.035 m, which is not guaranteed toe clearance. The path length sums planar Euclidean distances. A 3 m horizontal descent spans \(\sqrt{3^2+0.6^2}=3.059\) m along the ramp.

Let the assumed planar spawn be \((a,\alpha)\), the initial measured pose \((p_0,\theta_0)\) and the current estimate \((p,\theta)\). Positions are two-vectors in metres and angles are radians. The planar rotation \(R\) gives \(x=a+R(\alpha-\theta_0)(p-p_0)\). A 1 m positive X displacement at a minus 90 degree offset becomes a 1 m negative Y displacement. A heading error of 0.05 rad can cause about 0.94 m transverse drift over 18.8 m. This is a key limitation.

For goal displacement \((d_x,d_y)\), steering error is \(e=\mathrm{wrap}(\mathrm{atan2}(d_y,d_x)-\psi)\) where psi is estimated heading. Angular speed is clipped to 0.26 rad/s. With 0.1 rad error the command is 0.09 rad/s. At one metre with zero error the normal speed cap is 0.16 m/s. Cross-track distance divides the absolute planar cross product by segment length. IMU tilt is \(\arccos(1-2(q_x^2+q_y^2))\) for a normalized quaternion. A 0.48 rad limit is an experimental stop threshold. Capture span is max minus min stamp, limited to 150 ms. This is approximate temporal association and cannot correct motion blur.

## Scan callback correction

The queue holds at most 10 scans. With one message and no removals, occupancy is \(\min(10,0+1)=1\). This change does not alter registration geometry.

### Lab publication recheck

The sample has planar offset \(\sqrt{0.000852^2+(-0.000284)^2}\approx0.000898\) m from its frame origin. This is not a drift measurement. The planar z value is not a height observation.

## First stair attempt

The displayed y coordinate of 15.7208 m differs from nominal spawn by \(16.3-15.7208=0.5792\) m. This is not a measured travel distance because the settled initial pose is unavailable.

## Stair stop diagnostics

The displacement estimate is \(\sqrt{0.05782^2+0.38899^2}=0.3933\) m. Using the last projected center and the nominal edge gives 0.610 m longitudinal separation. Neither this estimate nor the global scan minimum equals foot clearance. For example, a 0.51 m forward return triggers the 0.55 m terrain stop even if the global minimum exceeds 0.46 m.

### Post-stop lab evidence

The last minimum range exceeded the global threshold by \(0.709946-0.46=0.249946\) m. The forward margin was \(0.841304-0.55=0.291304\) m. These are threshold differences, not foot clearances.

## Flat trial measurements

For dimensionless body orientation quaternion $q=(x,y,z,w)$, let $N=q^Tq$. The vertical component of the rotated unit up vector gives $	heta=arccos(1-2(x^2+y^2)/N)$ in radians. Require $0.95<N<1.05$ and clamp roundoff. For pure roll 0.49 rad, $x=sin(0.245)$, $w=cos(0.245)$ and $y=z=0$, so $N=1$ and acos(cos(0.49)) gives 0.49 rad, above 0.48 rad. Python uses math.degrees(peak) for display. This assumes a vertical reference and cannot identify the cause of tilt.

For planar positions represented by complex numbers in metres, displacement is $d=|p-p_0|$. Python uses abs(check()-initial). A change of 0.03 + 0.04j m gives sqrt(0.0009 + 0.0016) = 0.05 m. Drift and lateral slip can mimic progress. The observed 3.450 - 3.359 = 0.091 m reduction in estimated goal distance is a separate quantity.


## Extended approach and ascent attempt

The planned length is $L=17.10-12.85=4.25$ m. For initial scan position $p_0$ in metres and yaw $a$ in radians the line ends at $p_0+L(\cos a,\sin a)$. At zero yaw from the origin this gives (4.25, 0) m. At constant commanded 0.105 m/s, ideal time is $4.25/0.105=40.48$ s. Slip, stops and slope invalidate this ideal estimate. Estimated forward progress uses Python distance = 17.1-pose[1]. This planar measurement cannot validate ascent.


## Preview input correction

The input gate uses peak inclination in radians. A simulated peak of 0.2 rad exceeds the 0.1 rad preview limit and cancels even with Enter. The import fix leaves the path geometry unchanged.

## Stationary sensor profile

For sensor-frame coordinates $(x,y,z)$ in metres, $r=\sqrt{x^2+y^2}$ and $a=\mathrm{atan2}(y,x)$ in radians. A return at $(0.50,0,0)$ gives 0.50 m and zero radians, within the forward sector $|a|<0.65$ and near band $0.45\le r<0.55$ m. The projected height band is $[-0.12,0.25]$ m relative to the sensor. Heights are not floor elevations. The central strip groups raw returns into 0.1 m longitudinal bins. Missing bins do not prove free space.

## Bounded recovery

The post-stop minimum margin was $0.7569-0.55=0.2069$ m. This describes the later sensor sector only. During a hold, the dimensionless clear count increases by one for each checked clear scan with $t_i>t_{last}$ (timestamps in ns). A block resets the count. For clear stamps 2, 2, 3, 4, 5, 6 after stamp 1 the counts are 1, 1, 2, 3, 4, 5. Python uses self.last = max(self.last, stamp). The three-second deadline uses monotonic wall time. Five sampled scans cannot establish continuous clearance or foothold stability.

## Display translation

RViz adds a visual displacement to each path point in metres. For a planar point, $z_{display}=z+0.30=0.30$ m. Equivalent Python is z_display = z + 0.30. This changes neither the estimated robot height nor the control target.

## Stationary tread geometry

For each sensor, a unit quaternion with vector part u and scalar w rotates an XYZ point p into the body frame. With translation t in metres, \(c=2u\times p\) and \(p_b=p+wc+u\times c+t\). A positive quarter turn around z takes (1,0,0) to (0,1,0). Adding (1,0,0) yields (1,1,0) m.

The algorithm bins longitudinal x in 0.05 m intervals. On each side with 0.02 < |y| < 0.21 m it requires five points, a 10th to 90th percentile spread at most 0.035 m and bilateral median agreement within 0.035 m. Merge adjacent bins within 0.025 m of the first height and require two bins. For three bands with heights (0,0.10,0.20) m, Python np.diff gives (0.10,0.10) m. Both rises must be 0.06 to 0.18 m, differ by at most 0.035 m and have gaps no larger than 0.151 m. These heuristic thresholds assume a nearly level body and do not test foothold stability.

## Side profile occupancy

For each sensor, count body-frame points within 0.4 m of the centerline in 4 cm bins. For x and z in metres the zero-based indices are \(j=\lfloor(x-0.1)/0.04\rfloor\) and \(i=\lfloor(z+0.8)/0.04\rfloor\). The 40 by 55 grid spans 1.6 m vertically and 2.2 m forward. For x = 0.52 and z = 0.10 the indices are 10 and 22. Python uses np.histogram2d with z first. A dot means one to four returns and a hash means at least five. Lateral projection merges surfaces and cannot prove foothold clearance.


## Offline riser profile

Within a 0.42 m central strip, 10 mm horizontal bins nominate dense faces. Fit $x=sy+b$ by least squares to interior samples around each peak. The slope is dimensionless and b is the centerline position in metres. Require bilateral support and a 90th percentile absolute residual below 6 mm. Vertical limits are the 0.5 and 99.5 percentiles. With N sorted rows the two-column difference array has N-1 rows. For example, 0.874 minus 0.554 gives 0.320 m and 0.059 minus (-0.040) gives 0.099 m. Python uses np.median(diff,axis=0). These body-frame spacings assume a level robot and comparable upper-edge visibility. Occlusion biases the estimate. Thresholds were selected on this capture.

## Experimental swing adjustment and descent

For body-frame upper edges $(x_i,z_i)$ in metres and inferred run $d$ and rise $h$, estimate the one-based step index $k_i=\mathrm{round}((z_i+0.24)/h)$. A nominal level body origin 0.24 m above the floor is assumed. The first edge distance is the median of $x_i-(k_i-1)d$. For x = 0.554 m and z = -0.040 m with h = 0.10 m and d = 0.32 m, k = 2 and the estimated hidden edge lies 0.234 m ahead. The three accepted estimates must agree before motion continues.

For nominal foot offset f = ±0.19 m and decreasing route y, the gap is $g=\min_{0\le j<6}|y-y_0+jd-f-0.025|$ in metres. Python computes the extra amplitude as min(0.085, rise-0.018) times np.clip((0.14-gap)/0.07,0,1). At g = 0.02 m and h = 0.10 m the amplitude is 0.082 m. For each leg and normalized CHAMP swing phase $0<s<1$, add $\Delta z=A\sin^2(\pi s)$ and $\Delta x=0.38s\Delta z$. At s = 0.5 the vertical increment is 82 mm and forward increment is 15.58 mm. These increments are targets before inverse kinematics. They do not measure foot clearance.

For descent the dimensionless gain is $\mathrm{clip}(\min((y-13.35)/0.45,(17.15-y)/0.45),0,1)$. At y = 15 m gain equals one. Front and rear target z offsets are respectively -0.019 and +0.019 m. This nominal compensation is specific to the commissioning route.

Close scan rays require corresponding 3D returns within 0.018 m in the horizontal plane. Pitch rotates body coordinates using $x'=x\cos p+z\sin p$ and $z'=z\cos p-x\sin p$. Projected heights use an approximate body level. The test rejects inconsistent heights, sparse scans and unmatched returns. Roll, drift and occlusion can still affect classification.

## Pairing latency

Let scan and cloud stamps be integer nanoseconds. The signed lag in milliseconds is (cloud_ns - scan_ns) / 1e6. A cloud 100000000 ns earlier gives -100 ms, exceeding the absolute 20 ms limit. The callback loop tries up to twelve 0.01 s wall-time slices while stopped. An equal stamp gives 0 ms and still requires the geometric test. Scheduling overhead can extend elapsed time. The previous lab failure did not report lag.


## First-edge anticipation trial

For the approaching front pair use a nominal lead of 0.085 m/s times 0.50 s = 0.0425 m. At 0.15 m remaining and a 0.10 m rise the original gap 0.125 m becomes 0.0825 m. The resulting extra target is 0.082 times 0.0575 divided by 0.07 = 0.06736 m. This example assumes nominal speed and does not reconstruct the lab pose.


## Clock and pose checks

For consecutive planar samples in metres, $d=\sqrt{(x_i-x_{i-1})^2+(y_i-y_{i-1})^2}$. The 0.16 m limit remains active during duplicate simulation timestamps. A displacement (0.17,0) fails even at equal timestamps. For clock samples 100, 100, 101 ns after 100 ns, Python issues two zero commands before accepting the advancing sample. A monotonic wall timer bounds the wait at 0.75 s subject to callback latency.


## Scan-time attitude replay

For each scan time t select the nearest IMU and odometry samples by minimizing absolute timestamp difference. Limits are 20 and 110 ms respectively. The laser guard is unchanged. For x = 0.7044 m, z = -0.00168 m, body level zero and pitch -0.02684 rad, the projected height is about 0.257 m. The second tread model is 0.199 m. The 58 mm residual exceeds 45 mm. At pitch +0.01858 rad the height becomes about 0.225 m. Neither angle is independently verified at the scan time.


## Run 2948137

Observer rows 26 to 80 (zero-based) give (16.9379 - 15.5330) / 54.0337 = 0.0260 m per wall second including pauses. Controller pitch changed from +3.76 to -20.94 degrees over 0.309 simulated seconds. The clocks cannot be directly aligned.

## V2 feedback, contact and placement

The controller uses body coordinates forward x, left y and up z. Each row of the 4 by 2 matrix F is a measured foot center (metres), ordered LF, RF, LH, RH. Contact flags form a Boolean vector of length four. Roll and pitch are radians, IMU rates are radians per second. Simulation time is in seconds. Smooth gain S uses clipped u in [0,1] and \(S(u)=u^2(3-2u)\). At u = 0.5 the gain is 0.5.

### Speed and heading

For planar target error (dx,dy) in metres, desired yaw is atan2(dy,dx). Registered ascent uses \(-\pi/2+\operatorname{atan2}(dx,L)\), with lookahead L clipped to 0.55–0.70 m. Wrapped yaw error e produces \(w=\operatorname{clip}(1.25e,-0.30,0.30)\) rad/s. With dx = 0.06 m, L = 0.70 m and a southward heading, e is 0.0855 rad and w is about 0.107 rad/s. Translation pauses above 0.19 rad. The stage cap is scaled by attitude error and support count. Positive acceleration is bounded by 0.25 m/s squared. With a 0.04 s update, Python min(v, self.v+.25*dt) allows at most 0.010 m/s increase. Deceleration can be immediate.

### Landing target and swing

Let y0 be the first edge coordinate, y the estimated body coordinate, a the body yaw relative to the ascent axis and v the forward speed request in m/s. Predicted progress is \(f=y_0-y+F_{ix}\cos a-F_{iy}\sin a+0.125v\). The horizon is 0.125 s. With run D, nearest index is round(f/D) and signed distance d equals index times D minus f. In the crossing window (-0.05, 0.045] m, the extra x target is d + 0.05 m. For f = 0.30 m and D = 0.32 m, d = 0.02 m, so the proposed target is 0.37 m. This is a predicted target, subject to stance motion and slip. Outside the crossing window a short stance correction avoids requesting the edge itself.

For measured rise H the peak extra lift is \(A=\min(0.085,H-0.017)S((0.14-|d|)/0.085)\) metres within the stair region. The support residual is bounded at 0.025 m using tanh. At H = 0.10 m and d = 0.02 m, A = 0.083 m. CHAMP swing fraction s is dimensionless. The C++ layer latches the request at swing onset. Forward interpolation uses S((s-0.2)/0.6), vertical lift uses \(A\sin^2(\pi s)\). Mid-swing adds 0.083 m vertically and 0.035 m forward in this example. The forward correction decays during stance.

### Feedback and load transfer

A contact has an age from -0.030 to below 0.065 s, allowing small clock skew. Absent contact is ambiguous. With fewer than two supports the command stops, and persistent loss beyond 0.16 s aborts. A missing individual contact beyond 0.65 s also aborts. The support centroid is the arithmetic mean of the contacting foot coordinates. Body shift equals 0.15 times this centroid minus 0.42 per metre times the sum of nominal foot vectors weighted by extra lift in metres. Shift is clipped independently to 0.023 m and rate limited to 0.08 m/s. If only LF is absent and all lift terms vanish, nominal support y is -0.04333 m. Desired y shift is -0.0065 m. After 0.05 s the limit permits -0.004 m from zero. This is a position bias, not measured force distribution.

Pitch reference blends toward -0.17 rad during climbing and +0.15 rad during descent. For lateral sign l (+1 left) and fore sign b (+1 front), with roll r, pitch error e, rates P and Q, ramp gain G and support residual R, the vertical bias in metres is
\[
z_i=\operatorname{clip}(R+l(0.065r+0.005P)-b(0.060e+0.004Q+0.014G),-0.036,0.036).
\]
Angle gains are m/rad and rate gains m s/rad. At roll 0.12 rad with remaining terms zero, left correction is +0.0078 m and right correction is -0.0078 m. Gains are experimental. A rigid body and valid foot transforms are assumed. No stability proof follows from these bounds.


## Flat approach isolation

The approach moves toward decreasing y. Within each approach stage the running minimum is the best estimated y. If the current estimate increases from 16.90 to 17.04 m, retreat is 0.14 m and exceeds the 0.12 m trigger. This is a sampled odometry guard, not a physical braking distance. It assumes the commissioned route orientation.

## Reverse motion audit for run 3141502

With the robot facing decreasing world y, scalar retreat is $r_i=y_i-\min_{0\le j\le i}y_j$ in metres for successive supported approach samples. The recorded replay reached 0.145 m at 0.780 s, above 0.120 m. For the 154 timestamp-matched commands and 155 state times in seconds, the held forward request integrates to $\sum_{i=0}^{153}v_i(t_{i+1}-t_i)=0.2033$ m in the longitudinal body direction. This is a command integral, not measured travel.

~~~python
requested_m = np.diff(time) @ t['v']
retreat = p[1]-self.best_y
~~~
The first line uses NumPy arrays of elapsed simulation times and CSV rows. The second runs after the running minimum update.

## Pump 01 flat bypass

Nominal positions are two-vectors in metres. Starting at $(19.85,18.2)$ with yaw $\pi$ rad, follow the west and south corridors to $(1.05,6)$ then move east to $x=3,4,5,6$ m. The polyline length is $L=18.8+12.2+4.95=35.95$ m. A horizontal target prior $c=(4.5,8)$ gives yaw $\psi=\operatorname{atan2}(8-y,4.5-x)$ in radians. At $(3,6)$ this is 0.9273 rad. The inverse start alignment converts each plan point to scan odometry. With initial pose zero, the first waypoint appears at $(18.8,0)$ m.

~~~python
heading = math.atan2(8.-6.,4.5-3.)
first = local((0.,0.,0.), (1.05,18.2))
~~~

An offline check against hall_v07 OBJ triangle bounds intersecting the 0.01 to 0.65 m vertical band yielded a minimum nominal centreline to projected box distance of 0.85 m. This checks static geometry only. It excludes tracking errors and body sweep. The target prior comes from the orange mesh extent and the existing commissioning views. It cannot certify asset identity.

## Bypass lateral correction

Let $s,g,p$ be planar segment start, goal and current estimate in metres. With $L=\|g-s\|$ and dimensionless $u=(g-s)/L$, use $d=\min(L,\max(0,(p-s)\cdot u)+0.85)$ m. Aim at $s+du$. For a westward run at $(11,18.35)$ towards $(1.05,18.2)$ the aim becomes $(10.15,18.2)$ and the correction magnitude increases from about 0.86 to 10.01 degrees assuming westward heading. The lookahead is a tuning choice.

~~~python
ahead = min(length,max(0.,along)+.85)
point = (start[0]+ahead*ux,start[1]+ahead*uy)
~~~

## Early west corner revision

Nominal points in metres are $(1.85,18.2)$ and $(1.05,15.2)$. The diagonal is $\sqrt{0.8^2+3^2}=3.105$ m and total length is about 35.255 m. West to south gives $\mathrm{wrap}(-\pi/2-\pi)=+\pi/2$ rad. With yaw gain $0.9\,\mathrm{s}^{-1}$ the initial clipped request is $+0.26$ rad/s and translation is zero.

~~~python
length = 18 + math.hypot(.8,3) + 9.2 + 4.95
v,w,done = follow((1.90,18.2,math.pi),START,(1.85,18.2),-math.pi/2)
~~~

## Three-station bypass

The inspection prefix has six planar goals from START. Nominal distance in metres is
\[
L=18+\sqrt{0.8^2+3^2}+9.2+3.95\approx34.25.
\]
This assumes straight segments and excludes in-place rotation and walking drift. At C the aim vector is (-0.5, 2) m with yaw about 1.816 radians. The previous 0.85 m lookahead remains unchanged. Paired D455 image and point stamps must coincide in nanoseconds. See go2_inspection/MATH_EXPLANATION.md for local geometry and evidence criteria.

```python
route = PLAN[:6] if inspection else PLAN
drive("aim_"+label,(x,y),math.atan2(8.-pose[1],4.5-pose[0]))
```


## VLM-guided navigation

For a guided turn let $p_0,p\in\mathbb R^2$ be initial and current planar positions in metres. Reject $\|p-p_0\|_2>0.22$ to bound unintended translation. For example, offsets 0.18 and 0.14 m yield 0.228 m and stop the turn. The threshold is a simulation guard subject to scan drift.

~~~python
if guided and face is not None and math.dist(p[:2],start[:2])>.22:
    raise RuntimeError("Turn drift")
~~~

See [local geometry](guided_nav/MATH_EXPLANATION.md) for candidate selection.

## V2 sensor readiness

For each scanner, IMU and odometry timestamp $s_k$ and simulation clock $t$ in nanoseconds, signed age is $(t-s_k)/10^6$ ms. Require positive times and absolute age at most 600 ms. At 10.0 s and 9.5 s the age is 500 ms. A repeated stamp cannot advance the three-sample counter.

~~~python
fresh = now>0 and all(stamps.get(k,0)>0 and abs(now-stamps[k])<=600000000 for k in keys)
~~~
