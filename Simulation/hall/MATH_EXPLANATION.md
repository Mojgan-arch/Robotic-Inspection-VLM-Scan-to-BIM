# Geometry of the reference hall

## OBJ shading

For three vertices A, B and C in metres, $v=(B-A)\times(C-A)$ has square metre units. The face normal $n=v/\|v\|$ is dimensionless. For A = (0,0,0), B = (2,0,0), C = (0,1,0), v = (0,0,2) and n = (0,0,1). NumPy computes this as `np.cross(b-a,c-a)` followed by normalization. Zero length is rejected. Winding determines direction. Materials control surface colour separately.

## Phase 1.7 — terrain and flight

Coordinates, radii, rises, runs and margins use metres. Counts are integers. The reference uses a level XY floor and positive Z up.

### Elevation and stairs

1. The main deck height is $H=4$. Each flight rises $H/2=2$. For $n=12$ risers per flight, the rise is $2/12=0.16667$. The upper landing supplies the last riser, so the horizontal run is $(n-1)0.30=3.30$.
2. The test landing height is $h=6r$, where $r$ is the experimental riser. With $r=0.10$, the rise totals 0.60. Five horizontal treads of 0.32 occupy 1.60.
3. For ramp run $L=3$, grade is $100h/L=20$ percent. Angle $\theta=\arctan(h/L)=0.1974$ radians or $11.31^\circ$. Sloping length $\sqrt{L^2+h^2}=3.0594$. This is a geometric test specification.
4. With two rail strips of width 0.04, a 1.80 ramp has clear width $w=1.72$. A centred disc of radius $R=0.65$ leaves $w/2-R=0.21$ on each side. The lower main flight leaves $(1.59-0.08)/2-0.65=0.105$. This does not account for foot placement, pitch, stability or turn dynamics.

### Profile overlap

The new extrusions use planar YZ polygons $P_i$ and X intervals $[a_i,b_i]$. A common volume requires both an interval overlap $\min(b_1,b_2)-\max(a_1,a_2)>10^{-6}$ m and polygon overlap area at least $10^{-8}$ square metres. This separates the post in the stair gap from the two individual stair profiles. The method assumes aligned extrusions. Old products use enclosing boxes instead.

### Flight envelope

For a leg with XYZ endpoints $p,q$, define componentwise vectors $\ell=\min(p,q)$ and $u=\max(p,q)$. For obstacle box $[a,b]$ use $g=\max(0,a-u,\ell-b)$ componentwise. The centreline distance is $\|g\|_2$ because an axis-aligned leg fills its degenerate box. The residual is $\|g\|_2-R_f$. Diagonal legs are rejected.

The provisional sphere radius combines the 0.40 m protective radius and 0.20 m tracking allowance from configs/robotics/joint_orbit.json. Its original room coordinates are unused. At the girder the vertical separation is $8.05-7.18=0.87$. Subtract 0.60 to obtain 0.27. Over the duct the remaining gap is $7.18-6.30-0.60=0.28$. At the starting hover it is $1.00-0.60=0.40$.

~~~python
import numpy as np
theta_deg = np.degrees(np.arctan(0.60 / 3.0))
radius = 0.40 + 0.20
gap = np.array([0., 0., 8.05 - 7.18])
margin = np.linalg.norm(gap) - radius
~~~

The viewer projects a world point onto the camera right and up unit vectors using dot products. The depth buffer resolves visible surfaces. The route overlay intentionally disables depth testing. Visual crossings in this overlay are not collision measurements.

## Phase 1.6 — sections and clearance

All lengths and coordinates are in metres. The exterior width $w=0.50$, height $h=0.30$ and model plate thickness $t=0.015$ are synthetic parameters. Let $c$ equal one for a closed duct and zero for an open tray. Assume planar plates with no bend radius.

1. The bottom plate spans the full width. Remaining side height is $h-t(1+c)$, giving 0.270 for the duct and 0.285 for the tray. Both have a visible bottom width of 0.50. A view from above can distinguish the cover plate.
2. At bottom elevation $z=6.00$, the crossbar occupies $[z-0.08,z]=[5.92,6.00]$. The girder underside is at 8.05, so each rod spans $8.05-z=2.05$. The tray bar begins at $0.95-0.33=0.62$, leaving 0.02 to the adjacent column face at 0.60. This is a geometric gap only.
3. If two port frames have translations $p_1,p_2\in\mathbb R^3$ and outward unit axes $n_1,n_2$, the maximum absolute component of $p_1-p_2$ must be at most $10^{-7}$ m. Opposing axes satisfy $n_1+n_2=0$ within numerical tolerance. The air chain has nine nodes and eight links. The tray tree has fifteen nodes and fourteen links. The added port count is $2(8+14)=44$.
4. With cabinet handles at $y_b=1.32$ and the rack post faces at $y_r=2.90$, choose $y_c=(y_b+y_r)/2=2.11$. Conservative margin for radius $r$ is $\min(y_c-y_b,y_r-y_c)-r$. Subtract 0.65 and 0.55 from 0.79 to obtain 0.14 and 0.24 respectively.

~~~python
board, rack = 1.32, 2.90
centre = (board + rack) / 2
for radius in (0.65, 0.55):
    print(round(min(centre-board, rack-centre)-radius, 2))
~~~

The actual check considers every relevant product bound and both route segments. This example assumes closed doors, one robot and a level floor. It does not account for localisation errors, leg swing or maintenance activity.

## Phase 1.5 — rack and access

Coordinates, radii, lengths and margins below are in metres. For pump floor centre $(x,y,0)$ and dimensionless scale $s$, the discharge centre is $(x-0.63s,y,1.4s)$. Pump 1 at unit scale starts at $(3.87,8,1.4)$. Its flange, stub, check, spacer and isolator consume $0.08+0.20+0.36+0.18+0.50=1.32$. The remaining straight riser to the bend is $4.60-0.30-1.40-1.32=1.58$.

At centreline height $H$, the pipe underside is $H-0.15$. Subtract 0.15 for the shoe and 0.25 for the crosshead. The default underside of the crosshead is therefore 4.05. Each bearing pair must overlap in plan with vertical gap at most 0.001. This checks geometric seating only.

For a horizontal or vertical plan segment let $\ell,h$ be its componentwise minimum and maximum XY coordinates. For the obstacle box $[a,b]$ take the two-dimensional gap $g=\max(0,a-h,\ell-b)$ componentwise. The segment occupies its entire degenerate rectangle, so the exact planar distance to this box is $\|g\|_2$. The smallest value of $\|g\|_2-r$ over retained obstacles is the signed margin outside a circular envelope of radius $r$. Diagonal segments are rejected.

At the posts the nearest inner face lies at $3+0.1=3.1$. The centreline is at 4.0, so $g=(0,0.9)$. The Waffle margin is $0.90-0.55=0.35$. Go2's standing half-diagonal is $\sqrt{0.70^2+0.31^2}/2\approx0.383$. The assumed radius 0.65 adds approximately 0.267 for uncertainty and motion. Its remaining margin is $0.90-0.65=0.25$.

~~~python
import numpy as np
gap = np.array([0., 4.0 - 3.1])
margin = np.linalg.norm(gap) - .65
~~~

Objects above the greater of 1.30 and the profile headroom are excluded. Headroom assumptions are 0.85 for Go2 and 0.50 for Waffle. The common exclusion band dominates both. Product boxes overestimate curved footprints. Results assume a flat floor and one robot at a time.

## Phase 1.4 — suction routing

All coordinates and lengths are in metres. The hall basis vectors $X,Y,Z$ are dimensionless. Let $s$ be pump scale, $D$ the outer diameter, $r=D/2$ and $y_h$ the header ordinate. The pump inlet radius is $0.12s$ and the centreline elevation is $z=0.8s$. The layout assumes horizontal runs, uniform scale and axis-aligned equipment.

1. Subtract $1.30s$ from the pump centre X coordinate. For P-01 this gives $4.5-1.30=3.20$. The inlet is $(3.20,8,0.8)$. Move west by 1.10 to get the elbow corner at $(2.10,8,0.8)$. The header station is $(2.10,11.4,0.8)$.
2. The south surface of TK-01 is at $15-1.6=13.4$. Subtract the header ordinate, flange, stub, valve and tee allowance. The available feed is $13.4-11.4-0.08-0.27-0.50-0.30=0.85$. The signed length $(b-a)\cdot u$ must exceed $10^{-6}$ for endpoints $a,b$ and unit travel direction $u$.
3. For perpendicular unit directions $u,v$ pointing out from corner $C$ and bend radius $R=0.30$, the centre is $C+R(u+v)$. Subtract the radius along the unit bisector to obtain the arc midpoint $C+R(1-1/\sqrt{2})(u+v)$. Each midpoint offset is about 0.08787. A quarter turn has centreline length $\pi R/2\approx0.47124$. The outer pipe radius of 0.15 is smaller than the bend radius.
4. A 0.40 m concentric transition changes the default outer radius from 0.15 to 0.12. Its linear radius at axial distance $d$ is $0.15-0.03d/0.40$. Halfway along, the radius is 0.135.

~~~python
import numpy as np
feed = 15 - 1.6 - 11.4 - .85 - .30
offset = .30 * (1 - 1 / np.sqrt(2))
length = np.pi * .30 / 2
~~~

For every interface, paired world positions must agree to $10^{-7}$ m per axis and the outward unit normals must oppose each other. Seven equipment endpoints have degree one, five tees have degree three and 48 other products have degree two. The sum $7+5(3)+48(2)=118$ counts every link twice. A depth-first search checks connectivity independently of this count. Treating valves as traversable edges through their products gives topological reachability only. It cannot predict flow direction, head loss or capacity.

## Hall envelope

Let $L,W,H,t$ denote exterior length, exterior width, wall height and common wall and floor thickness in metres. All are positive and finite, with $2t<\min(L,W)$. The model assumes a level floor and axis-aligned walls.

1. South and north walls span $L$. Each occupies thickness $t$ along Y.
2. Remove those two strips from the side walls. Their length is $W-2t=20-2(0.2)=19.6$ m.
3. The east wall starts at $\mathbf{o}=(L-t,t,0)=(29.8,0.2,0)$ m. Its size is $\mathbf{s}=(t,W-2t,H)=(0.2,19.6,9)$ m.
4. Adding vectors gives its upper corner $(30,19.8,9)$ m. This keeps the two corner strips free of overlapping wall volumes.

For a local vertex $\mathbf{p}\in\mathbb R^3$ in metres, the world point is $\mathbf{p}+\mathbf{o}$. The homogeneous transform is a dimensionless identity rotation with a metre translation in its last column. For $N$ world vertices, the coordinate matrix is $N\times3$. Compare each axis minimum and maximum against $\mathbf{o}$ and $\mathbf{o}+\mathbf{s}$ with absolute tolerance $10^{-6}$ m.

```python
import numpy as np
np.add((29.8, 0.2, 0), (0.2, 19.6, 9))  # [30, 19.8, 9]
```

Matching extrema cannot establish wall topology or detect every interior defect. The tolerance tests serialization and provides no estimate of sensor accuracy.

## Frame layout and clearance

All distances are in metres. Frame indices $i=0,\ldots,5$ and row indices $j=1,\ldots,7$ are dimensionless.

1. A square post has side $c=0.40$. Across five bays, pitch $p=(L-2t-c)/5=(30-0.4-0.4)/5=5.84$. Each west face is at $x_i=t+ip$. The first two centres are 0.40 and 6.24.
2. The inner span is $s=W-2t=19.60$. A 0.16 wide joist starts at $y_j=t+js/8-0.08$. The first starts at 2.57. Its clear length is $p-c=5.44$.
3. The 0.15 thick roof sits between the walls. Its lower face is at $H-0.15=8.85$. Subtract 0.80 for girder clearance (8.05) or 0.30 for joist clearance (8.55). These are geometric limits before adding equipment.

## Face contact

For two axis-aligned boxes with lower and upper three-vectors $a^-,a^+,b^-,b^+$, the signed overlap along each axis is

$$d=\min(a^+,b^+)-\max(a^-,b^-).$$

The test uses componentwise extrema. Three positive components above $10^{-8}$ m mean penetration. Two positive components and one within tolerance of zero mean face contact. The first south post and first girder share a $0.4\times0.4$ m patch at elevation 8.05.

~~~python
low, high = np.array([0.2, 0.2, 0]), np.array([0.6, 0.6, 8.05])
other_low, other_high = np.array([0.2, 0.2, 8.05]), np.array([0.6, 19.8, 8.85])
overlap = np.minimum(high, other_high) - np.maximum(low, other_low)
# [0.4, 0.4, 0.0] metres
~~~

This test assumes solid axis-aligned boxes. It cannot evaluate load transfer or joint strength.

## Phase 1.3 — equipment

Take body radius $r>0$ and body height $h>0$ in metres. The vertical circular extrusion satisfies $x^2+y^2\le r^2$ in local coordinates for $0\le z\le h$. The hatch begins at $h$, has diameter $0.45r$ and rises $0.04h$. Hence the default diameter is $2(1.6)=3.2$ m and total height is $1.04(5)=5.20$ m. The solid represents the exterior envelope. It gives no usable liquid capacity.

The dimensionless pump scale $s>0$ multiplies lengths and local offsets. At $s=1.2$, the size vector is $1.2(2.6,1,1.4)=(3.12,1.20,1.68)$ m. For a horizontal extrusion, the local basis is $(\mathbf e_y,\mathbf e_z,\mathbf e_x)$, the cyclic permutation of the three world unit axes. A local point $(u,v,w)$ in metres maps to $(w,u,v)$ before adding the profile origin and equipment placement. Thus extrusion depth runs along positive X.

Given a base centre $(x_c,y_c,0)$ and size $(a,b,c)$, the lower corner is $(x_c-a/2,y_c-b/2,0)$ and the upper corner adds the size. For TK-01 these are $(4.4,13.4,0)$ and $(7.6,16.6,5.2)$ m. The pump row ends at $8+1/2=8.5$ m in Y. The gap between row envelopes is $13.4-8.5=4.9$ m.

~~~python
radius, height, scale = 1.6, 5.0, 1.0
size = np.array([2*radius, 2*radius, 1.04*height])
low = np.array([6., 15., 0.]) - size * [0.5, 0.5, 0.]
gap = low[1] - (8 + 0.5*scale)
~~~

The signed overlap test above conservatively encloses curved surfaces in boxes. A positive row gap does not certify navigation. The equipment bounds tolerance of 0.001 m allows for tessellation of circles. Exact radius and depth are checked directly on the IFC body profile and extrusion.
