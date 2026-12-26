# Geometry and decision checks

## Causal input

For image time $t$ in simulation nanoseconds the earlier track is $T_{<t}=\{r:r_t<t\}$. The query pose is the last earlier planar pose $(x,y,\psi)$ in metres and radians, with the nominal start before the first travel sample. The spatial memory module recomputes landmarks from earlier observations. At B, preflight and A are available. At C the history also includes B. Only the current image is sent as pixels.

~~~python
prior=context(m,t,*pose,["LEFT","FORWARD","RIGHT"])
~~~

## Expected horizontal position

The nearest remembered casing surface $p\in\mathbb R^3$ uses nominal metres. Invert the earlier half-turn approximation to return to scan odometry. Subtract the recorded camera origin $b$ in metres. Let $(q,w)$ be the unit inverse quaternion, with $q$ the negated vector part of the recorded orientation.

$$d=(19.85-p_x,18.2-p_y,p_z)-b,\qquad (x,y,z)=d+2q\times(q\times d+wd).$$

~~~python
delta=np.array([19.85-point[0],18.2-point[1],point[2]])-pose[:3]
q=-pose[3:6]
x,y,z=delta+2*np.cross(q,np.cross(q,delta)+pose[6]*delta)
~~~

The camera link axes are forward, left and up. Use the recorded flattened $3\times3$ pinhole matrix $K$. With $x>0$, focal lengths and principal point in pixels, project to $u=c_x-f_x y/x$ and $v=c_y-f_y z/x$. Only points in the 640 by 480 frame qualify.

~~~python
u,v=K[2]-K[0]*y/x,K[5]-K[4]*z/x
~~~

For $(x,y,z)=(2,1,0)$ m, $f_x=f_y=320$ px and $(c_x,c_y)=(320,240)$ px, the result is $(160,240)$ px. The normalized horizontal coordinate is $1000u/640=250$. The model estimates an assembly centre $s$ in the same dimensionless scale. With $s=500$, the absolute residual is 250 units or 160 px.

~~~python
gap=round(abs(obs["center_x"]-expected),1)
~~~

Residuals above 250 trigger clarification. This 25% screening threshold is a heuristic because a surface point and an assembly centre are distinct. A small residual cannot prove correspondence. Occlusion, multiple machines, pose drift, rendering and different visible faces can all bias it. The model and memory share the same episode, so this is not an independent accuracy metric.
