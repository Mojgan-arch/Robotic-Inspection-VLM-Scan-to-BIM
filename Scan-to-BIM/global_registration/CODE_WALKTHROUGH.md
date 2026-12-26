# Implementation walkthrough

Run the README commands in order. The existing camera pipeline supplies D455 association and pedestal alignment. local_lidar(a) verifies that its reconstructed camera frame agrees before transforming LiDAR. NumPy performs regressions and medians. IfcOpenShell reads the hall envelopes and propagates the parent placement to the parts.

~~~python
T,offsets=solve(scans,control)
geometry.edit_object_placement(f,product=pump,matrix=T.copy(),should_transform_children=True)
~~~

The east check runs after solve. Only hall control surfaces are read for registration. No equipment target coordinates or evaluation labels enter the solver. The exported model is reopened for schema checks and part bounding-box centre comparisons. The SVG uses a 30 pixel per metre scale with reversed screen Y.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Pose composition | Quaternion and pedestal alignment | register.py | world, local_lidar | 18–35 | NumPy
Control surface bounds | Tessellated extrema | register.py | bounds | 37–42 | IfcOpenShell
Plane selection and slopes | Histogram and linear fit | register.py | planes | 44–60 | NumPy
Rigid transform | Median rotation and offsets | register.py | rotation, solve | 62–75 | NumPy
East check and serialization | Residuals and component centres | register.py | run | 77–134 | IfcOpenShell
Plan projection | XY to screen | plan.py | draw | 4–21 | SVG

Known pose recovery, sparse input rejection and view disagreement rejection passed. These synthetic tests do not establish survey accuracy. Next verify independent correspondences.
