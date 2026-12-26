# Corridor and stability constraints

For a planar estimate $p\in\mathbb R^2$ in metres and a sampled trail $T\in\mathbb R^{N\times2}$ in metres, use $d(p)=\min_i\|T_i-p\|_2$. Distances to samples can exceed distances to a continuous path. A centerline sample at $(17.136,18.192)$ and the logged estimate $(17.143,17.471)$ differ by approximately 0.721 m.

~~~python
dist = np.linalg.norm(self.xy-xy,axis=1)
i = int(dist.argmin())
~~~

For heading $\theta$ in radians, sample $p+l(\cos\theta,\sin\theta)$ every 0.2 m from 0.4 m. Stop extending above 0.32 m offset and offer endpoints within 0.28 m. In a straight aisle $1.6\sin(28^\circ)=0.751$ m, exceeding the endpoint limit. Lidar clearance reserves 1 m when proposing a move. These discrete samples cannot certify the swept robot footprint.

The driver stops above 0.40 m estimated offset or 0.28 rad body tilt (about 16 degrees). Linear and angular command caps are 0.13 m/s and 0.18 rad/s. These are development thresholds awaiting simulator validation.

## Recorded V3.1 run 214855

The 5,763 logged command rows contain tilt in radians. The largest sampled tilt was $0.244657\times180/\pi=14.02^\circ$. This maximum only describes recorded command times. The development stop threshold is $0.28$ rad. Continuous-time peak tilt is unknown.

~~~python
import math
peak_deg = math.degrees(max(float(row["tilt"]) for row in commands))
~~~

Here commands is a CSV dictionary reader over travel.csv. Do not treat 5,763 correlated samples as independent trials.
