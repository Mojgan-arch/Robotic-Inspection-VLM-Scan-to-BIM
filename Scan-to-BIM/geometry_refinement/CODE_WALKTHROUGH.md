# Implementation walkthrough

Run the README sequence in separate processes. The existing camera code validates correspondence and maps the three D455 point sets to pedestal coordinates. Custom estimators use NumPy and never import the evaluator. IfcOpenShell edits a separate model copy and moves the free side port while the connected start stays fixed.

~~~python
estimates=[height(q,o) for q in clouds]
new=float(np.median(estimates))
o["center"][2]+=(new-o["size"][2])/2
~~~

The contour estimator uses 10 mm bins in a horizontal strip about the pipe axis. It rejects discontinuous profiles, missing curvature and unsupported fits. The exporter updates sample counts, removes stale support residual properties, verifies port coincidence, reopens the model and checks the moved endpoint. audit() redirects the existing evaluator within its own process and rejects changed connectivity or an unexpected set of changed dimensions.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Vertical edge | Ordered height gaps | refine.py | height | 15–27 | NumPy
Tangent circle | Grid search and residual | refine.py | tangent | 29–48 | NumPy
View consensus and length | Median and axial subtraction | refine.py | refine | 50–81 | NumPy
Placement and extent | Edit depth and free port | refine.py | write | 83–114 | IfcOpenShell
Paired error | Signed deltas and absolute values | audit.py | audit | 7–37 | Python and bim_accuracy

Four synthetic tests passed for a known tangent, flat contour rejection, a supported height and an unbroken face. The paired evaluation changed only three of 37 dimensions. See README for the measured changes. Future tests should include partial occlusions and independent scenes.
