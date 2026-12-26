# Geometry and coordinate conventions

The import keeps a right-handed Z-up frame with one Blender unit per metre. Every inspected model, link and visual has zero roll, pitch and yaw (radians). For a vertex $p$ and translations $t_i$ in $\mathbb R^3$ measured in metres,

$$p_W=p+t_{model}+t_{link}+t_{visual}.$$

For plate zero the base box dimensions are $(0.50,0.01,0.15)$ m. Local corners use independent signs $p_i=\pm d_i/2$. The positive corner plus $(4.5,7.493,0.08)$ m gives $(4.75,7.498,0.155)$ m. Rotated poses require rotation matrices before addition and are rejected.

    offset = tuple(map(sum,zip(pose(model),pose(link),pose(v))))
    points = [tuple(a+b for a,b in zip(pt,offset)) for pt in verts]

OBJ references start at one. Vertex reference 4//1 selects Python index 3. The source winding determines face orientation.

    faces.append(tuple(int(t.split("/")[0])-1 for t in line.split()[1:]))

For $N=25212$ points in an $N\times3$ array, each axis interval is $[\min_j p_{ji},\max_j p_{ji}]$. The laptop check measured [0,30], [0,20], [-0.2,9] m. The vertical span includes below-floor geometry.

    bounds_m=[[min(axis),max(axis)] for axis in axes]

Camera optical direction is local negative Z. The overview displacement is $(0,22,-30)$ m. Blender chooses a quaternion aligning that axis while tracking up with local Y. The preview is perspective and should not be used to measure distances from pixels.
