# Discrete visual control and bounded motion

At decision time $k$, the policy receives one $480\times640\times3$ RGB image, allowed action names, scalar laser ranges in metres and up to six past actions. The output $a_k$ must belong to $\mathcal A_{capture}\cap\mathcal A_{now}$. An invalid response stops the session. A repeated INSPECT on a new frame at rest yields a candidate. The two views can be correlated.

For scan index $i$, $\theta_i=\theta_{min}+i\Delta\theta$ in radians. A sector uses the minimum valid range within 0.35 rad of its centre, requiring six returns. The forward envelope covers 0.70 rad on each side and requires twelve returns. The short forward goal is $s^*=\min(1.4,d_{ahead}-1.08)$ metres when allowed. At 2 m clearance it is 0.92 m. The 1.30 m live forward gate may end motion earlier.

~~~python
step=min(1.4,r["ahead"]-1.08)
~~~

For displacement $(dx,dy)$ in metres from the start of the primitive and initial yaw $a$ in radians, progress is $s=dx\cos a+dy\sin a$ and lateral deviation is $e=-dx\sin a+dy\cos a$. The angular correction is saturated to 0.18 rad/s with gains 0.9 per second and 0.7 rad per metre per second. At heading zero and displacement (0.7,0.08) the correction is -0.056 rad/s. Translation is 0.14 m/s. A separate rotation aims at signed 0.61 rad with a nominal 0.24 rad/s cap before live shaping and 0.06 rad stopping tolerance. These are simulation heuristics.

~~~python
s=dx*math.cos(a)+dy*math.sin(a)
cross=-dx*math.sin(a)+dy*math.cos(a)
~~~

The offline replay lacks directional range measurements. Only the synthetic tests exercise action exclusion and simple integration. Four independent images give no valid estimate of arrival probability. Future lab evaluation should measure completed tasks, intervention count, decision latency and path length with observer truth isolated from inference.

## Local request timing

Let $t_0,t_1$ be monotonic seconds immediately before and after the model call. The bridge rejects a response if $t_1-t_0 \\ge 240$ seconds. For a 38 s response the nominal margin against the controller's 260 s deadline is 222 s before communication overhead. The controller checks its own deadline independently. This example is illustrative.

~~~python
elapsed = time.monotonic()-start
if elapsed >= 240:
    raise RuntimeError("Late inference")
~~~

One request is permitted at a time. With $i$ replies sent and $c$ controller acknowledgments, $i-c$ is either zero or one. A new frame requires equality. This invariant detects stale replies without relying on synchronized clocks.

## Timing hold

For four header timestamps $s\in\mathbb{Z}^4$ in simulation nanoseconds sharing one clock, $a_i=(t-s_i)/10^6$ gives signed age in ms. The spread is $\Delta=\max a_i-\min a_i$. Ages of 10, 30, 80 and 400 ms give 390 ms, above 350 ms even though all are within 550 ms. Compare integer stamps before rounding.

```python
if max(stamps.values())-min(stamps.values())>350000000:
    raise Skew(now,stamps)
```

The retry budget uses one second of monotonic wall time, independent of simulation speed. Recovery requires simulation time to advance. Timestamp agreement alone cannot establish spatial accuracy.

## Live turn envelope and discontinuity checks

For simulation elapsed time $t\ge0$ in seconds, cap signed angular velocity at magnitude $c(t)=\min(0.16,0.05+0.20t)$ rad/s. The slope is in rad/s². At 0.25 s a requested -0.24 rad/s becomes -0.10 rad/s. This bounds startup magnitude, not acceleration after a reversal.

```python
cap = min(.16, .05+.20*max(0., elapsed))
return max(-cap, min(cap, w))
```

For consecutive sampled planar positions $a,b\in\mathbb R^2$ in metres and yaw angles in radians, stop if $\|b-a\|_2>0.15$ or $|\mathrm{wrap}(\psi_b-\psi_a)|>0.22$. A 0.23 rad change triggers even at zero displacement. Timestamp gaps are logged in ms. The latest IMU and scan poses may span different intervals and cannot independently establish slip.

## Full scan guard

For $N$ beams in the scan frame, let $G$ index finite ranges within the advertised bounds and at least 0.01 m. SPARSE means $|G|<100$. NEAR means $\sum_{i\in G}1[r_i<0.55\,\mathrm{m}]>0$. Both can hold. A 360-beam scan starting at $-180^\circ$ with one degree spacing and a 0.54 m hit at index 90 reports $-90^\circ$ even if the front is clear.

```python
n = int(good.sum())
close = int(np.count_nonzero(good & (r < .55)))
```

After cancellation the next allowed set excludes FORWARD. A new valid observation is necessary because the interrupted displacement is unknown.

## Recheck eligibility

In the Velodyne frame require exactly one valid return under 0.55 m, at least 100 valid beams, $0.50\le r<0.55$ m and $|\theta|\ge155^\circ$ after wrapping. For $r=0.5127$ m and $\theta=164^\circ$, $r(\cos\theta,\sin\theta)\approx(-0.493,0.141)$ m. This locates a return, without identifying its source.

```python
return r[j]>=.50 and abs(bearing)>=math.radians(155)
```

Each accepted pair of scan and odometry timestamps in nanoseconds must advance in both coordinates. Three pairs must pass within 1.2 wall seconds after halt. Estimated turn displacement remains the Euclidean distance from the original start, with the same 0.22 m limit. The discrete samples cannot rule out motion between readings.

## Bounded response generation

For attempt index $i\in\{0,1\}$ the generation limit is $B_i=6144+2048i$ tokens. A length stop followed by a retry allows at most $6144+8192=14336$ generated tokens across requests. Image and prompt tokens are separate. A retry requires elapsed wall time below 180 seconds. Acceptance requires elapsed time below 240 seconds. The latter is a rejection deadline, not a guarantee of network cancellation.

```python
options=dict(temperature=.25,num_ctx=12288,num_predict=6144+2048*attempt,seed=42+attempt),
```

For offered finite action set $A$, a decoded action must belong to $A$. For example, if only LEFT and STOP are offered, FORWARD fails validation regardless of response length.
