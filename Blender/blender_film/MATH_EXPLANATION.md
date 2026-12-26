# Stage 8 | Time and camera geometry

For shot j with source start a_j and N_j frames, local integer index i runs from zero through N_j - 1. The source frame is a_j + i. The output frame is
\[f=1+i+\sum_{k<j} N_k.\]
Playback at 24 frames per second gives 768/24 = 32 s of replay and 384/24 = 16 s of reconstruction. A, B and C each occupy 72 frames or 3 s. The C shot includes a 24-frame lead. Edited times do not recover elapsed simulation time.

| Output frames | Source frames | Camera |
|---|---|---|
| 1-96 | 1-96 | WholeHall |
| 97-216 | 144-263 | Rear |
| 217-312 | 700-795 | WholeHall |
| 313-432 | 900-1019 | Rear |
| 433-528 | 1508-1603 | Rear |
| 529-600 | 1604-1675 | Rear A |
| 601-672 | 1730-1801 | WholeHall B |
| 673-768 | 1901-1996 | Rear C |
| 769-1152 | 1-384 | Inspection |

## Eased tracking

Assume a rigid Go2 parent with local +X forward and +Z up. For N greater than one use dimensionless normalized time and cubic easing
\[u=i/(N-1),\quad t=3u^2-2u^3,\quad dt/du=6u(1-u).\]
Relative camera speed vanishes at shot endpoints. Parent motion continues. For the Follow shot at normalized midpoint t = 0.5, the setback b is 1.11 m and lateral offset y is -0.08 m. The Blender camera centre in metres is
\[c=(-b,y,0.52+0.35(b-0.72))=(-1.11,-0.08,0.6565).\]
Blender aligns the local negative Z axis with the vector from c to the target (0.04,0,-0.11) m using Y as camera up. Aspect stays fixed throughout.

    u = i/(count-1)
    rows.append((len(rows)+1,camera,start+i,label,u*u*(3-2*u)))
    cam.location = (-back,y,.52+.35*(back-.72))

The web scale is 1280/1920 = 2/3 on both axes. Lanczos resampling yields 1280 by 720 pixels. CRF controls encoder quality and does not guarantee a fixed byte count.


## Revision 8.1 | Screen coordinates

At fixed depth d in metres and sensor width W in mm, normalized horizontal displacement is $fx/(Wd)$ for focal length f in mm and local offset x in metres. Replacing 24 mm by 19 mm requires multiplying camera-plane offsets and sizes by $24/19$. A 0.19 m offset becomes 0.24 m. Depth is unchanged.

    factor = cam.data.lens/19.0
    obj.location.x *= factor

## Revision 8.2 | World-space composition

This replaces the parent-relative camera equations above for the five Rear shots. Let E and T be world eye and target vectors in metres and M the 4 by 4 homogeneous transform of the Go2 parent. Convert both to camera-parent coordinates before computing the viewing axis.

\[e=M^{-1}[E,1]^T,\quad q=M^{-1}[T,1]^T,\quad d=(q-e)_{xyz}.\]

    inv = root.inverted()
    cam.location = inv @ Vector(eye)
    cam.rotation_euler = (inv @ Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()

For Approach at eased t = 1 the eye is (2.50, 2.28, 1.50) m and the target is (3.66, 6.65, 0.48) m. These equal the A shot endpoints so turning the robot does not turn the inspection camera. Follow tracks west and Turn tracks south in this specific hall.

For a point at positive optical depth Z, project right and up distances X,Y in metres to image-width units using $(u,v)=19(X,Y)/(36Z)$ assuming a horizontal 36 mm sensor and 19 mm focal length. At 16:9 vertical limits are +/-0.28125. The test reserves top and bottom bands and checks a 0.92 by 0.92 by 0.55 m robot envelope and pump bounds [3.18,5.82] by [7.48,8.52] by [0,1.46] m. Corners predict image extent but cannot test line of sight.

## Revision 8.3 | Sightlines and HUD

The updated A eye is (1.45,1.54,2.23) m and its target is (3.73,7.30,0.84) m. Approach ends there. For camera depth z and a local film corner c the visible width is $W=2|z c_x/c_z|$. Moving the navigation panel by $0.49W$ moves its left edge from -0.479 to 0.011 image widths relative to centre. Each object uses its own depth.

    ratio = 2*abs(corner.x/corner.z)
    items.append((obj,x,.49*ratio*abs(z)))

For origin O, endpoint P and triangle vertices A,B,C in metres solve
$O+t(P-O)=A+u(B-A)+v(C-A)$.
A nonparallel hit requires $0<t<1$, $u,v\ge0$ and $u+v\le1$. These parameters are dimensionless. At t = 0.4 on a 5 m segment a surface obstructs the ray at 2 m. Coplanar rays are excluded. Two robot targets for 504 frames plus three equipment targets for 264 frames give 1800 checks.

    u,v,t = (h*s).sum(1)/det,(q@delta)/det,(f*q).sum(1)/det

## 8.4 | Tracking and display-only geometry

The three-dimensional mount offset is (0.28, 0, 0.062) m in Go2 coordinates. For the 4 by 4 evaluated world matrix M, the homogeneous mount point is $p=M[0.28,0,0.062,1]^T$. At zero yaw with root (3,6,0.26122348) m this gives (3.28,6,0.32322348) m. Blender projects the evaluated mount using the active lens. For normalized coordinates (u,v) from the lower left, the design grid uses $x=1920u$ and $y=1080(1-v)$. The centre maps to (960,540) pixels.

    p = world_to_camera_view(self.s,self.cam,self.mount.matrix_world.translation)
    x,y = 1920*p.x,1080*(1-p.y)

For each six-vertex marker with centroid c and vertex v in metres, $v'=c+g(v-c)$. The mean stays c. Perspective gain 2.25 gives a 20.25 mm radius from 9 mm. The orthographic gain is 1.55. Sizes are chosen for the recorded point density and projected view, not physical range estimates.

    groups[:] = centers + gain*(groups-centers)

For the closing comparison, let r be the unit camera-right vector and c the orbit centre. The presentation transform is $p'=0.59p+0.41c \pm 1.30r$ in metres. The two displayed centres are 2.60 m apart, half the 5.2 m orthographic width. No comparison metrics are computed on the scaled display.
