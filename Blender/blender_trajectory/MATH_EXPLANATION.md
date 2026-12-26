# Planar replay mathematics

The input is an N by 4 matrix of simulation time in nanoseconds, hall X and Y in metres and yaw in radians. A constant Blender height comes from Stage 2. A scalar tilt cannot determine separate roll and pitch. Camera translations use another frame and are excluded from root positioning.

Unwrap angles by adding multiples of $2\pi$ to minimize successive differences. A change from 3.13 to -3.13 becomes about +0.0232 rad. Within contiguous chunks use up to seven neighbours on either side, with $w_j=\exp[-(t_j-t_i)^2/(2\sigma^2)]$ and $\sigma=0.24$ s. The filtered pose is $\sum w_j p_j / \sum w_j$ for three-component poses. At one sigma the weight is 0.6065.

    a[:,3] = np.unwrap(a[:,3])
    w = np.exp(-.5*((a[near,0]-a[i,0])/2.4e8)**2)
    b[i,1:] = np.average(a[near,1:],axis=0,weights=w)

Maximum planar shifts measured at source samples were 0.05994 m and 0.05465 m. These are smoothing changes, not accuracy estimates.

For contiguous intervals the fractional frame increment is $24\Delta t/6$ with time in seconds. A 0.5 s interval spans two frames. Each crossed half-frame threshold gives an interpolation fraction. A linear pose is $p_L+\alpha(p_R-p_L)$.

    clock += (u-t)*1e-9*FPS/SPEED
    alpha = (round(prev)+j+.5-prev)/(clock-prev)

Gaps above 0.5 s receive two endpoint frames. Capture gaps use 72 identical poses (3 s) at the verified sensor timestamp. A at 747.781 s uses the 743.680 s body sample. The 169469.126 s interruption receives a cut between consecutive frames. No velocity should be inferred across it. The SVG uses a 23 pixel per metre overview with inverted screen Y. Future foot placement must respect the cut and holds.
