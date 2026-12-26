# Measurement model

An IFC object placement and solid placement compose into a 4 by 4 transform T in the hall frame. For centre-origin profiles and unit extrusion direction u, compute the axial midpoint \(c=T_{1:3,4}+T_{1:3,1:3}u h/2\) in metres for depth h. This midpoint differs from the volume centroid of a taper. No second registration is performed.

~~~python
T=placement(obj.ObjectPlacement)@get_axis2placement(m.Position)
direction=T[:3,:3]@m.ExtrudedDirection.DirectionRatios
center=T[:3,3]+direction*m.Depth/2
~~~

For matched centres a and b in three dimensions the distance is \(e=1000\|b-a\|_2\) mm. The pedestal offsets (-0.636, 0.799, -0.079) mm give 1.024 mm. The centre RMSE is \(\sqrt{\sum e_i^2/N}\) over N equally weighted solids. The unsigned axis angle is \(\arccos(|u^Tv|)\), converted to degrees. It ignores reversal and cannot measure rotation around the extrusion axis.

~~~python
return float(np.linalg.norm(np.subtract(a,b))*1000)
~~~

Compare rectangle widths, heights and depths, cylinder lengths and outside diameters, and both taper diameters ordered from the pump outwards. For M scalar measurements, \(\Delta_j=1000(y_j-x_j)\) mm and \(MAE=\sum|\Delta_j|/M\). A 0.370 m tail versus 0.320 m gives +50 mm. The reference taper starts at the far end, so the profile order is reversed for positive X. These rules are specific to P-01.

~~~python
center_rmse_mm=float(np.sqrt(np.mean(distances**2)))
dimension_mae_mm=float(abs(errors).mean())
~~~

The intersection of undirected internal edge sets has five members. External edges are excluded from both sets. The next comparison should expand the scope only when additional piping is measured.
