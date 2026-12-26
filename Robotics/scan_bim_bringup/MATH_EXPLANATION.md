# Horizontal projection
The external converter bins sensor-frame points by angle \(\theta=\operatorname{atan2}(y,x)\) and retains the shortest horizontal range \(r=\sqrt{x^2+y^2}\) per bin. Coordinates and ranges are metres. The initial z band is [-0.12,0.25] m relative to Velodyne. A point (3,4,0) gives 5 m at 0.9273 rad, or 100 grid widths at 0.05 m resolution. Python equivalent is math.hypot(3,4). The band assumes a nearly level robot and may miss overhead hazards. Known cells equal total cells minus unknown cells marked -1. This count cannot establish metric accuracy.

## First stationary map

With 0.05 m cells the grid spans \(16.2\times19.75\) m. Known cells occupy \(2228(0.05)^2=5.57\) square metres including occupied and free cells. The fraction \(2228/(324\times395)=1.74\%\) describes this grid only, not factory coverage.

## Phase 3.2 read-only frontier preview

For resolution s in metres per cell, the square half-width is \(r=\lceil0.45/s\rceil\) cells. At 5 cm this requires a 19 by 19 all-free window, an initial conservative assumption. Frontiers are free cells adjacent to unknown in eight directions. Breadth-first search counts four-connected steps k from the robot. Score \(G/(1+ks/1\,\mathrm{m})\) uses the nearby frontier count G within an extra 0.4 m square margin. For G=20 and k=20 the score is 10. Only paths of at least 0.3 m qualify. No visibility, dynamic obstacle or turn feasibility is implied.

### Lab TF inventory

The configured SLAM transform period is \(T=0.02\) s, corresponding to \(1/T=50\) Hz nominal. This parameter does not measure live message frequency.

## Phase 3.2 TF correction

At 0.05 m resolution the start window requires \(19^2=361\) free cells. One unknown cell among 360 free cells prevents initialization. This differs from a global shortage of frontiers. Outside cells count as blocked. Duplicate TF and insufficient local free space are independent hypotheses.

### Stationary start rejection

The 19 by 19 square contains \(359+2=361\) cells. The predicate requires 361 free cells. For row and column offsets (i,j), the map-axis displacement between cell centers is \((0.05j,0.05i)\) metres. Unknown cells remain blocked.

## Phase 3.3 simulated frontier navigation

For sensor position \(p\) in map metres and beam angle \(a\) in radians, sample \(p+t(\cos a,\sin a)\) at intervals of one third of the cell width up to 3 m or 0.15 m before a finite return. Stop at positive map costs. Near-field samples are inferred, not direct measurements. For the temporary planning mask accept an unknown cell only on such a ray with at least 16 original free cells in its 5 by 5 neighborhood. This is a heuristic. The original SLAM grid is unchanged. At 0.05 m the two offsets correspond to (0.40,0.05) and (0.45,0.05) m from the start cell center. Both must pass to clear an otherwise free 361-cell window.

Breadth-first search uses four neighbors. With nearby frontier count G, heading difference a and path length d in metres, score \(G(1+0.25\cos a)/(1+0.35d)\), with 0.35 per metre. For G=27, d=1 and a=0 the score is 25. This proxy can favor noisy frontiers. Retain at most 1.2 m of path per update and exclude endpoints near recent starts. Cap forward speed at 0.12 m/s and yaw rate at 0.30 rad/s. These are command bounds only.

## First FollowPath failure and bounded diagnostic

The configured checker requires planar translation greater than 0.08 m within 20 s of its baseline. Rotation alone yields zero planar displacement. For example, a change of 0.03 and 0.04 m gives 0.05 m. The trial measures displacement from trial start, not the internal Nav2 baseline. Path heading is \(a=\operatorname{atan2}(\Delta y,\Delta x)\), with quaternion components \(z=\sin(a/2), w=\cos(a/2)\).

## Phase 3.3.2 scan odometry trial

The measured endpoint delta in Gazebo was (0.19132,-0.28291) m, norm 0.34153 m. The 0.000 m readout rounds to millimetres. It cannot establish exact zero.

For current return p in the odom plane, transform it to \(x=R(\theta)p+t\) using a 2 by 2 rotation and translation t in metres. A nearest keyframe point q has unit normal n from its neighbors. The signed residual is \(e=n^T(x-q)\) m. With \(u=Rp\), the Jacobian row is \((n_x,n_y,-u_y n_x+u_x n_y)\) for increments in m, m and rad. Solve weighted least squares against -e, update the pose, and iterate up to ten times. A 0.05 m residual gets weight 0.025/0.05=0.5. Reject insufficient support, rank loss, ill conditioning, large median error or abrupt jumps. A single wall cannot constrain motion parallel to itself. For the synthetic offset (0.09,-0.06) m and 0.02 rad, the solver recovered parameters within 0.003 absolute tolerance. The correction composes with the original base transform, preserving the original stream for comparison.

## Scan callback correction

The queue holds at most 10 scans. With one message and no removals, occupancy is \(\min(10,0+1)=1\). This change does not alter registration geometry.

### Lab publication recheck

The sample has planar offset \(\sqrt{0.000852^2+(-0.000284)^2}\approx0.000898\) m from its frame origin. This is not a drift measurement. The planar z value is not a height observation.
