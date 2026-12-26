# Implementation walkthrough

Run the two README commands in order. The source digest pins the resumed inspection. cloud(a) recovers the full D455 cloud in the pedestal frame, checking the alignment against the original color-selected pump points. fit(rim,clouds) uses the flange axes to isolate adjacent surfaces. Scene-specific search windows prevent following unrelated distant services.

~~~python
P=T[:3,:3]@row["face"]+T[:3,3]
d=T[:3,:3]@row["axis"]
system.connect_port(f,port1=last,port2=incoming)
~~~

write(branches,T,path) creates swept circles and a tapered solid. IfcOpenShell handles placement and port nesting. The custom verification reopens the IFC, checks schema diagnostics, tessellates all five new objects, and checks opposed axes and coincident origins. Reciprocal relationships count once per unordered pair. Twelve ports produce five connected pairs and two open survey ends.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Local cloud alignment | Sensor and pedestal transforms | pipes.py | cloud | 11–20 | NumPy
Axial projection | Distance and median bins | pipes.py | fit | 22–44 | NumPy
Surface residuals | Radial mismatch per observation | pipes.py | add | 45–56 | NumPy
Piecewise fit | Breakpoint and survey limits | pipes.py | fit | 57–77 | NumPy
Orthonormal axes | Cross product | pipes.py | frame | 79–85 | NumPy
Hall geometry | Transform and extrude | pipes.py | write | 87–132 | IfcOpenShell
Connectivity | Opposing axes and unique pairs | pipes.py | verify | 134–151 | IfcOpenShell

All four tests passed on the laptop including sparse rejection, a synthetic upper profile, orientation and round-trip checks. The axis assumptions exclude downstream bends. Acquire oblique views before extending the graph.
