# Synchronization and spatial display

Let $t_i$ be a nondecreasing sequence of source timestamps in nanoseconds on the 1996-frame presentation track. For a decision record with image timestamp $s$, choose $1+\min\{i:t_i\ge s\}$ using zero-based array indices. Each decision remains visible until the next. The compressed clock represents the source observation, not exact inference latency. Recorded outcomes summarize the step.

    frame = int(np.searchsorted(times,e["stamp"]))+1

CHECK records align with frames 1604, 1730 and 1925. At 24 fps the inclusive span [1604,1675] lasts 72/24 = 3 seconds. Snapshot A has RGB time 747781000000 ns and laser time 747700000000 ns. Their absolute difference is 81 ms. B and C differ by 14 and 28 ms. All satisfy the 100 ms pairing bound.

For an N by 3 matrix of sensor positions in metres, discard nonfinite rows and retain positions satisfying $\sqrt{x^2+y^2+z^2}\le8$. A point (3,4,0) has range 5 m and azimuth 0.9273 rad.

    points = points[np.linalg.norm(points,axis=1)<=8]
    angles = np.arctan2(points[:,1],points[:,0])

Divide sorted points into 18 batches. Batch j appears after 2j frames. Rays persist for three frames. The last batch starts at 34/24 seconds. These timings do not estimate the firing rate. For display, $p_W=t_B+R_B(p_L+[0.2,0,0.1177]^T)$ with metre translations and an assumed aligned sensor on the level rig. The first example point becomes (3.2,4,0.1177) in the body frame. No global registration accuracy is implied.

For camera-local overlays at depth d, perspective width is $2d|x_c/z_c|$ from a frame corner. Orthographic width is $2|x_c|$. At 38 m width, a panel spanning 0.24 widths occupies 9.12 scene metres. Texture and font sizes are display choices. Future work can use more recorded snapshots to reduce gaps.
