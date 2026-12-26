# Forward kinematics and floor contact

Coordinates use metres and radians, with X forward, Y left and Z up. The pinned COLLADA files store a 4 by 4 transform. Applying it to an N by 3 vertex array uses row vectors.

    xyz = xyz @ mat[:3,:3].T + mat[:3,3]

For example, the calf origin becomes (0.0005,-0.00085,0) m. For each child, world translation and rotation obey $p_c=p_p+R_p d$ and $R_c=R_p R_i(a)$ with three-component offsets and 3 by 3 rotations. Blender parenting evaluates these operations. The independent check accumulates offsets before rotating.

    origin += rotation @ offset

For equal lengths $L=0.213$ m, thigh angle $q=0.98$ and calf joint angle $-2q$, horizontal contributions cancel. Foot drop is $2L\cos(q)=0.237292$ m. A calf vertex $(x,y,z)$ relative to its knee has height relative to the foot of $x\sin q+(z+L)\cos q$. The maximum downward extent sets clearance.

    depth = max(c["foot_radius"], -np.min(np.sin(q)*v[:,0]+np.cos(q)*(v[:,2]+length)))
    height = 2*length*math.cos(q)+depth

The resulting body origin is 0.261223 m high on a flat floor. The front left foot centre is (0.1934,0.142,0.023932) m relative to the floor below the root in body heading axes. Visual contact does not predict dynamic stability. Terrain and gait require separate constraints.
