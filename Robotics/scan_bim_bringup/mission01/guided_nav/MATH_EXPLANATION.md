## Compact decision recovery

For N permitted actions and five visual codes, the first schema allows at most $5N$ pairs before validation. Retries allow $N$ action values. For five options this gives 25 pairs and five retry values. The output cap is 128 tokens per attempt. Even a small schema can truncate.

~~~python
allowed = list(context["options"])
cues = ["clear_floor","wall","obstacle","pump","uncertain"]
~~~

# Geometry of guided navigation

Assume a common nominal spawn, planar scan odometry, metres and counterclockwise radians. For N valid lidar returns and proposed heading offset $\theta$, compute two length-N vectors
$$f_i=r_i\cos(a_i-\theta),\quad b_i=r_i\sin(a_i-\theta).$$
With ten or more rays within 0.32 rad, use $c=\min(\{4\}\cup\{f_i:f_i>0,|b_i|<0.50\})$ m. Otherwise return zero. A central 2.2 m hit with sufficient supporting rays and no nearer obstacle leaves 1.2 m after the initial 1 m margin. Missing hits cannot establish free space.

~~~python
forward = r*np.cos(a-theta)
side = r*np.sin(a-theta)
strip = (forward>0)&(abs(side)<.50)
return float(forward[strip].min(initial=4.0))
~~~

For an M by 2 memory array $X$, $s_j=\sum_{k=1}^j\|X_k-X_{k-1}\|_2$ in metres. Map current and proposed XY to nearest indices i and j. Require $s_j-s_i\ge0.18$ m and endpoint error at most 0.75 m. For samples at 0, 0.4 and 0.8 m on a straight line, moving from 0 to 0.45 gives 0.4 m progress and 0.05 m error. Drift and nearby parallel aisles can bias this estimate.

~~~python
ds = np.linalg.norm(np.diff(self.xy,axis=0),axis=1)
self.s = np.r_[0.,np.cumsum(ds)]
~~~

See README.md for replay inputs, results and planned lab checks.

## Viewpoint feedback

A look of 63.59 degrees is limited to 30 degrees per decision. Each subsequent angle comes from a new observation. For estimated planar body positions in metres, suppress a repeat check while $\|x-x_{last}\|_2<0.40$. A shift has a maximum length of 0.8 m subject to the same clearance tests. This proposal cannot guarantee an independent camera baseline.

~~~python
shift = bool(last and "xy" in last and math.dist(xy,last["xy"])<.40)
budget = .8 if shift else min(2.4,remaining-2.)
~~~

For camera and pedestal estimates $c_i,b_i\in\mathbb R^3$ in a common odometry frame, require two distinct crop hashes with P-01, $\|c_i-c_j\|_2\ge0.35$ m and $\|b_i-b_j\|_2\le0.30$ m. Another valid label takes precedence and requests review. Archived A and B give approximately 0.789 m and 0.034 m respectively. Geometry alone cannot validate text.

~~~python
baseline = math.dist(a["camera"],b["camera"])
disagreement = math.dist(a["pedestal"],b["pedestal"])
~~~

## Separate stage documentation

The laboratory packer includes the [closed-loop inspection guide](../guided_closed/MATH_EXPLANATION.md) from its own stage directory. Earlier navigation notes remain here for reproducibility.

## Stationary recovery revision

The current packer produces guided_recovery.zip. See [decision recovery](../guided_recovery/MATH_EXPLANATION.md) for the attempt budget, deployment and validation. Previous package names refer to earlier runs.
