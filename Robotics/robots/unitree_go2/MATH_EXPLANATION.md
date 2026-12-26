# Dependency coverage

Let \(D\) be the set of declared system requirements resolved by rosdep after excluding workspace packages and \(I\) the installed set. The dimensionless missing count is \(m=|D\setminus I|\). Three distinct apt packages were reported, so \(m=1+1+1=3\). If all three become available and nothing else changes, the expected count is zero. Rerun rosdep to measure it. This calculation cannot detect undeclared plugins or predict stability. No gait model has been evaluated.

### Lab dependency recheck

The second lab check confirmed \(m=0\), a decrease of three declared missing packages. Runtime controller availability is a separate measurement.

## Phase 2.3 lab build

The configured controller period is \(T=1/f=1/(250\,\mathrm{Hz})=4\,\mathrm{ms}\). Four legs with three joints each yield 12 effort commands per update. The configured 100 Hz state publication period is 10 ms. Neither rate has been measured.

### Standalone launch observation

The expected active controller count is \(1+1=2\) for the configured broadcaster and trajectory controller. Count only those two names with state active. A screenshot cannot measure contact stability.

### Default-world controller check

The observed roll and pitch in degrees are \((0.000723,-0.002533)180/\pi\approx(0.041,-0.145)\). The model origin was 0.2395 m high. For a walking trial compare fresh planar poses using \(d=\sqrt{(x_1-x_0)^2+(y_1-y_0)^2}\) in metres. A single sample cannot measure drift.

### Phase 2.4 short walk and planned hall spawn

From the two Gazebo poses, \(d=\sqrt{(0.218376-0.082835)^2+(0.018722+0.006279)^2}=0.13783\) m. Yaw changed by \((0.056729+0.015330)180/\pi=4.13\) degrees. These asynchronous endpoints do not measure path length or speed.

### Phase 2.5 hall spawn

For stationary samples compute \(d_{max}=\max_i\sqrt{(x_i-x_0)^2+(y_i-y_0)^2}\) in metres and \(\Delta z=\max_i z_i-\min_i z_i\) in metres. Two illustrative samples 0.003 m and 0.004 m apart along the horizontal axes give 0.005 m displacement. Sparse samples cannot rule out vibration between readings.

### Phase 2.6 idle check

The largest sampled offset was at sample 5, \(\sqrt{0.060^2+(-0.010)^2}=0.06083\) mm. Height range was \(1000(0.240290-0.239660)=0.630\) mm. The first sample was already 0.15088 m beyond the requested spawn x. This prior offset is excluded from idle drift.

### Phase 2.7 hall movement

Using idle sample 5 as a proxy for the start, \(d=\sqrt{0.215740^2+(-0.049870)^2}=0.22143\) m and \(\Delta\psi=(-0.170934+0.066428)180/\pi=-5.99^\circ\). World Y displacement is not body-frame tracking error. These endpoints lack synchronized command timestamps.

### Phase 2.8 sensor headers and RViz

The first stamp is \(1665+300000000/10^9=1665.3\) s. Sequential CLI calls do not estimate intersensor skew. For a cloud of \(N\) points, report \(100N_{finite}/N\) percent with finite XYZ when \(N>0\). For example 900 finite triples among 1000 give 90 percent. Missing returns can reflect scene geometry.

### Phase 2.9 single-cloud checks

Finite fractions were \(100(214482/307200)=69.82\%\), \(100(10763/18000)=59.79\%\) and \(100(7040/7040)=100\%\). Compare points via \(p_b=R_{bs}p_s+t_{bs}\), with sensor and body vectors in metres and a dimensionless 3 by 3 rotation. L1 roll and yaw were 164.955 and 89.983 degrees. Raw sensor Z cannot be interpreted as hall height.

### Phase 2.10 stationary overlap

For a unit quaternion with vector part v and scalar w, let K be the 3 by 3 cross product matrix of v. Then \(R=I+2(wK+K^2)\). For cell width h in metres, store each integer triple \(\lfloor (Rp+t)/h\rfloor\) once. A 90 degree yaw and translation (1,0,0) m send (0.15,0.25,0) m to (0.75,0.15,0) m, cell (7,1,0) at 0.1 m. For 20 shared cells out of 100 and 40 occupied, the directional fractions are 0.2 and 0.5. Empty denominators yield None. Stamp spread is the maximum minus minimum timestamp in ns divided by one million for ms. Latest transforms assume rigid mounts and a stationary robot.

### Phase 2.11 lab overlap and Phase 2.12 paths

At 10 cm the same 1325 cells give \(1325/6811=19.45\%\) and \(1325/4479=29.58\%\) with different denominators. The stamp spread is \((8230530000000-8230500000000)/10^6=30\) ms. Coarser cells change both denominators.
