# Stage 7 | Geometry and timing

## Sampling the fused cloud

For assigned class counts n_i and total N, the display quota is
\[k_i=\min(n_i,\operatorname{round}(15500 n_i/N)+170).\]
The extra allowance preserves small classes. For 428 of 49,253 cells the quota is 305. NumPy permutes each group without replacement using seed 42. The displayed array is 16521 by 4, with three local coordinates in metres and one dimensionless class ID. Unknown cells are excluded. Do not estimate class prevalence from this subset.

    take = min(n,round(15500*n/sum(counts))+170)

## Local registration and profiles

Assume a rigid local-to-hall transform with orthonormal rotation R of size 3 by 3 and translation t in metres. For a hall vertex row h, local coordinates satisfy
\[p=(h-t)R.\]
For example the hall translation itself maps to (0,0,0). The subtraction broadcasts over all vertex rows.

    v = (v-transform[:3,3])@transform[:3,:3]

A box uses all eight combinations of centre plus or minus half-size. A 2.59049 m base spans 1.295245 m on each side of its centre along that axis. For an axial profile use the cyclic orthogonal unit axes a,b,d with a along the length L. End signs are -1 and +1.
\[p_s(u)=c+sLa/2+r_s(b\cos u+d\sin u),\quad 0\le u\le 2\pi.\]
Each ring has 64 intervals and a repeated endpoint. For radius 0.43962 m the diameter is 0.87924 m. Different end radii describe a taper.

    ring[:,axis] += sign*p["length"]/2
    ring[:,(axis+1)%3] += r*np.cos(t)
    ring[:,(axis+2)%3] += r*np.sin(t)

## Consistency

For each product concatenate the three minima and three maxima into a six-vector B. The test uses
\[E=1000\max_j\|B_{fit,j}-B_{IFC,j}\|_\infty.\]
The factor converts metres to millimetres. The observed 0.498 mm is below the 2 mm display tolerance. Equal bounds can still hide surface errors. The frame window is inclusive, so 265 through 384 lasts (384 - 265 + 1)/24 = 5 seconds. The reveal order is editorial and carries no sensor timing claim.
