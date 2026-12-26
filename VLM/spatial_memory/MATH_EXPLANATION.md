# Mathematics of causal spatial recall

## Track and camera coordinates

A travel sample is $(t,x,y,\psi)$ with simulation time in ns, nominal planar position in m and yaw in rad. Use the existing bypass nominal start $(19.85,18.2,\pi)$ and approximate the initial scan base as $(0,0,0)$. A half turn about Z gives $(19.85-X,18.2-Y,Z)$ for a scan-frame point. This ignores residual initial yaw and translation and preserves scan-frame height. For camera A the input $(17.199,11.985)$ yields $(2.651,6.215)$ m. The transform is approximate and uses no world truth.

For the registered $480\times640$ float depth array, assume axial depth $d$ in metres, pixel intrinsics $f_x,f_y,c_x,c_y$, and a forward-left-up camera link. Use the inner half of each pump body or casing box on each axis. Retain at least 100 valid pixels between 0.2 and 6 m. RGB and depth must differ by at most 75 ms for these stationary captures. A differs by 65 ms. The limit is a replay heuristic.

$$p=(d,(c_x-u)d/f_x,(c_y-v)d/f_y)$$

For $N$ valid pixels the array is $N\times3$. At the principal point with $d=2$ m the local vector is $(2,0,0)$ m. The recorded unit quaternion $(q,w)$ with $q\in\mathbb R^3$ rotates each point before translation $b$.

$$P=p+2q\times(q\times p+wp)+b$$

~~~python
local = np.stack([d,(cx-u[mask])*d/fx,(cy-v[mask])*d/fy],axis=1)
world = local+2*np.cross(q,np.cross(q,local)+pose[6]*local)+pose[:3]
xyz = np.median(world,axis=0)
~~~

The first group with every prior surface estimate within 1 m receives the new point. Group location is the coordinate-wise median. A and B have X estimates 3.7814 and 4.2883 m, yielding 4.0349 m. Adding C at 3.5646 m shifts the median to 3.7814 m. This order-dependent rule measures proximity, not identity probability.

## Visits, novelty and time

The index $g=(\lfloor x/0.5\rfloor,\lfloor y/0.5\rfloor)$ is dimensionless. At $(4,8)$ m the cell is $(8,16)$. Consecutive samples in a cell count once per entry.

~~~python
return math.floor(x/.5), math.floor(y/.5)
~~~

For each offered direction at offsets $+0.61,0,-0.61$ rad, project four positions 0.5, 1, 1.5 and 2 m ahead and deduplicate their cell keys into $K$. With visited set $V$, novelty is $|K\setminus V|/|K|$. One previously visited cell among four gives 0.75. Novelty does not indicate traversability.

~~~python
scored[name]=round(len(keys-seen)/len(keys),3)
~~~

At image time $t$ the prompt uses only records with timestamps below $t$. Integer nanoseconds allow an inclusive snapshot at $t-1$. The viewer instead includes the selected observation. The last earlier travel pose approximates the query pose. The nominal start is used before travel begins.
