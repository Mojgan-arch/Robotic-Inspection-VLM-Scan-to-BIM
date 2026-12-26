# Forward motion and camera geometry

For consecutive XY positions in metres, let $v=p_{i+1}-p_i$ in metres per frame. Use unwrapped yaw in radians to compute the unit vector $u$ at the mean heading and its left normal $n=(-u_y,u_x)$. Signed progress $f=v\cdot u$ and lateral step $l=v\cdot n$ must satisfy $|l|\le0.55f$. This bounds the travel angle to approximately 28.81 degrees around the nose. A pure backward step with zero lateral component projects to zero.

For a violating step, minimize $(s-f)^2+(0.55s-|l|)^2$ over nonnegative s. The solution is

    edge = np.maximum(0,(f+slope*abs(l))/(1+slope**2))

For 0.01 m forward and 0.02 m lateral, the projected forward step is about 0.01612 m. Tiny steps under 0.00015 m are suppressed. Distribute residual endpoint displacement across samples in proportion to input step lengths and repeat. Reject failure after 500 passes. The acceptance tolerance is 1e-10 m.

    error = goal-v.sum(0)
    v += weight[:,None]*error

The original short retreat between A and interruption is replaced by a turn at A. Frame 1690 remains a discontinuous edit. Retain all original yaw values. Check progress against both endpoint headings to a tolerance of 1e-8 m. The resulting 1994 tested steps passed. The largest position edit is 0.24730 m. Recompute the Stage 5 diagonal gait and inverse kinematics on the new positions.

For a horizontal 38 m orthographic span at 16:9, vertical coverage is $38(9/16)=21.375$ m. The view centred at (15,10) covers the 30 by 20 m floor. The camera height of 7.98 m excludes the roof beams. The rear camera centre is $p-0.72u$ at body height plus 0.52 m. At yaw zero it trails along negative X.

    cam.location = (-.72,0,.52)

The segment intersection check rejects triangle hits at fractions strictly between zero and one. A centre ray is a limited proxy for full visibility. Future checks can sample the silhouette.
