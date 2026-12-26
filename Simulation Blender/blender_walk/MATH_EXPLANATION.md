# Kinematics of the presentation gait

## Heading and trajectory

For consecutive positions $p_i$ in metres and unwrapped yaw in radians, use the mean yaw to define a two-component unit vector $u=(\cos h,\sin h)$. Signed progress is $s=u^T(p_{i+1}-p_i)$. A displacement (-0.026,0) at yaw near minus pi produces approximately +0.026 m. At frame 164 the nose of the rig already points along negative X.

Filter motion intervals with a Gaussian of width four frames. Alternating odd and even projections share a deficit between free endpoints with binary weights. A deficit of 0.02 m moves two free endpoints by 0.01 m each in opposite directions. A radial cap of 0.09 m preserves proximity to the source. Fixed ends and a finite iteration budget allow residual backward movement.

    correction = np.maximum(0,-dot)/(weight[i]+weight[i+1])
    p[i,:2] -= (weight[i]*correction)[:,None]*v
    p[i+1,:2] += (weight[i+1]*correction)[:,None]*v

## Foot placement

Accumulate planar distance plus 0.24 metres per radian of turn. Swap diagonal pairs near 0.121 m after at least four frames. A support foot retains its world XY anchor. Swing interpolation uses $3t^2-2t^3$ for normalized time t. At t=0.5 the foot is halfway across and reaches its peak, 0.043 m for a 0.2 m stride.

    result[lo:hi+1,:2] = anchor+(3*t*t-2*t**3)[:,None]*(target-anchor)
    result[lo:hi+1,2] = min(.043,.32*np.linalg.norm(target-anchor))*np.sin(pi*t)**2

## Inverse solution

Transform the target to a hip-relative three-vector $(x,y,z)$ in metres. The signed lateral offset is $sD$ with side sign s and D=0.0955 m. Both leg segments have length L=0.213 m. With $d=\sqrt{y^2+z^2-D^2}$, remove hip abduction before solving the two-link triangle. Select the negative knee branch.

    down = (y*y+z*z-D*D)**.5
    hip = atan2(y,-z)-atan2(side*D,down)
    knee = -acos((x*x+down*down)/(2*L*L)-1)
    thigh = atan2(-x,down)-knee/2

For a left target (0,0.0955,-0.237292) m the angles are approximately (0,0.98,-1.96) rad. Project the calf vertices relative to the foot centre onto world vertical and subtract the minimum height error up to four times. Compare forward kinematics with the adjusted target. The test found peak clearance of 43.00 mm on the flat floor. A terrain-aware extension would need local contact planes.
