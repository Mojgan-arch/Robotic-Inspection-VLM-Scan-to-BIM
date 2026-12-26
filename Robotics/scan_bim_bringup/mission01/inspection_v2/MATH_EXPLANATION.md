# V2 geometry and decision limits

## Visual veto

For a 480 by 640 RGB frame let I be the mean channel intensity in the central 280 by 400 crop. Horizontal differences in intensity units measure horizontal texture. The fraction
$$q=\frac{1}{280\cdot399}\sum_{y,x}[|I_{y,x+1}-I_{y,x}|>4]$$
is dimensionless. Remove translations when q is below 0.001. The archived wall frame had 17 strong differences out of 111720, giving about 0.000152. Texture can occur on walls and disappear on floors. This heuristic complements range checks.

~~~python
middle = rgb[100:380,120:520].astype(float).mean(axis=2)
return bool(np.mean(np.abs(np.diff(middle,axis=1))>4)<.001)
~~~

## Local motion

With N valid ranges in metres and bearings in radians, project into the proposed direction theta. In a strip of half-width 0.50 m use the nearest positive longitudinal hit capped at 4 m. Require ten rays within 0.32 rad of the heading. A 2.2 m hit leaves at most 1.2 m after the planning margin. Candidate endpoints must advance at least 0.18 m along the nearest sampled trail and remain within 0.75 m of it.

~~~python
forward = r*np.cos(a-theta)
side = r*np.sin(a-theta)
strip = (forward>0)&(abs(side)<.50)
~~~

## Verification

For camera and pedestal positions in a common 3D odometry frame, two distinct P-01 crops require $\|c_i-c_j\|_2\ge0.35$ m and $\|b_i-b_j\|_2\le0.30$ m. For example, 0.50 m camera separation and 0.10 m pedestal disagreement pass these bounds. Another recognized label requires review.

~~~python
baseline = math.dist(a["camera"],b["camera"])
agreement = math.dist(a["pedestal"],b["pedestal"])
~~~

Three views feed six component groups. For each of 64 grid origins the fraction of cells observed in at least two views must reach 0.30 with at least 30 cells for that origin to pass. For example 12 shared cells among 40 yield 0.30. Require a passing centered grid, median fraction of at least 0.30 and more than 32 passing origins, plus the visual assessment and identity gates.

~~~python
return p["cells"] >= 30 and p["shared"] >= .30
~~~

See README.md for measured replay limits and the lab protocol.

## V2 sensor readiness

For each scanner, IMU and odometry timestamp $s_k$ and simulation clock $t$ in nanoseconds, signed age is $(t-s_k)/10^6$ ms. Require positive times and absolute age at most 600 ms. At 10.0 s and 9.5 s the age is 500 ms. A repeated stamp cannot advance the three-sample counter.

~~~python
fresh = now>0 and all(stamps.get(k,0)>0 and abs(now-stamps[k])<=600000000 for k in keys)
~~~
