# Axial surface estimation

Each registered observation is an N by 3 matrix in metres. Use the existing pump rim centre and half-length to obtain the face centre f. The unit outward axis u is local negative X or positive Z. For each point p compute \(a=(p-f)^T u\) and \(r=\|(p-f)-au\|_2\). Since u is a coordinate axis, deleting its column gives the transverse vector.

~~~python
p=np.vstack(clouds)-face
a=p@u
r=np.linalg.norm(np.delete(p,k,1),axis=1)
~~~

The radial median of each 10 mm bin with at least 20 returns suppresses outliers. The initial flange radius must agree with the pump rim within 12 mm. For the side transition, search breakpoints b at 5 mm intervals over [0.25,0.65) m. Minimize mean squared error in square metres for \(r(a)=r_0+m(\min(a,b)-a_0)\) with dimensionless slope m. Use equal bin weights.

~~~python
x=np.minimum(s[region],b)-end
slope,start=np.polyfit(x,y[region],1)
~~~

With a start at 0.090 m and breakpoint at 0.480 m the transition spans 390 mm. The radius increases from 120.15 to 148.91 mm. The straight model stops at the first subsequent bin deviating by over 3 mm. The upper radius is estimated from the visible interval before 0.23 m. The 40.19 mm leading gap is a continuity assumption.

For a 4 by 4 placement T the outlet at axial distance a maps to \(R(f+au)+t\). The side survey limit is (2.35366, 8.00126, 0.80010) m. Port pairs must coincide within 0.0000001 m in the serialized model. This numerical test measures internal consistency. Fit residuals use the same points as estimation and cannot establish external accuracy.
