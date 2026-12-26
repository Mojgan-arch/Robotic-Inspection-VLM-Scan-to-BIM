# Recovery mathematics

Each archived D455 transform has a 3-vector in metres and a unit quaternion. With a fixed planar camera mount of translation t and yaw a, recover the body rotation and position in scan odometry.

\[
R_b=R_c R_z(-a),\quad b=c-R_b t.
\]

~~~python
pos=pose[:3]-rot@np.array([tx,ty,tz])
~~~

Let u and v denote the recovered preflight and A body positions in the horizontal plane. The nominal start and logged A position are s and h. Estimate the initial odometry heading using the two bearings.

\[
\psi_0=\psi_s+\arg(v-u)-\arg(h-s).
\]

~~~python
yaw=start[2]+bearing(first,station)-bearing(start,xy)
~~~

Check the two segment lengths within 0.08 m and the inferred heading against preflight within 0.04 rad. The nominal A position (2.915, 5.647) m and start (19.85, 18.2) m give approximately 21.08 m of displacement. The existing projected function maps the current pose into this route frame. Assumptions include unchanged scan odometry and a rigid camera. Stay within 0.18 m and 0.35 rad of the last logged pose and 0.40 m of the corridor.

The original 0.60 s sensor gate remains. During reacquisition, each timestamp must advance and lie within 0.25 s of simulation time. Six qualifying samples at 10 Hz span roughly 0.5 s. A monotonic wall-time deadline of 10 s bounds the wait.

~~~python
if max(abs(now-t) for t in times)>250000000:
    count=0
    continue
~~~

The stationary window permits 0.04 m and 0.06 rad relative motion and tilt up to 0.18 rad. Recovery from the last valid pose allows at most 0.15 m and 0.25 rad. These are engineering limits, not calibrated uncertainties. See README for observed tests and future measurement needs.
