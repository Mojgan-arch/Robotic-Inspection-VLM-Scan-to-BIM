# Corridor and stability constraints

For a planar estimate $p\in\mathbb R^2$ in metres and a sampled trail $T\in\mathbb R^{N\times2}$ in metres, use $d(p)=\min_i\|T_i-p\|_2$. Distances to samples can exceed distances to a continuous path. A centerline sample at $(17.136,18.192)$ and the logged estimate $(17.143,17.471)$ differ by approximately 0.721 m.

~~~python
dist = np.linalg.norm(self.xy-xy,axis=1)
i = int(dist.argmin())
~~~

For heading $\theta$ in radians, sample $p+l(\cos\theta,\sin\theta)$ every 0.2 m from 0.4 m. Stop extending above 0.32 m offset and offer endpoints within 0.28 m. In a straight aisle $1.6\sin(28^\circ)=0.751$ m, exceeding the endpoint limit. Lidar clearance reserves 1 m when proposing a move. These discrete samples cannot certify the swept robot footprint.

The driver stops above 0.40 m estimated offset or 0.28 rad body tilt (about 16 degrees). Linear and angular command caps are 0.13 m/s and 0.18 rad/s. These are development thresholds awaiting simulator validation.
