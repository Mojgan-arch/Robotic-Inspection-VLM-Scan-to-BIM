# Parametric geometry reconstruction – Code Walkthrough

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../CODE_WALKTHROUGH.md).

## Geometry pipeline and verification

Run parametric.py after fusion. The project selects axial and height bands for this family of assemblies. NumPy performs percentile calculations and least squares. The custom mesh exporter builds end caps and indexed triangles. The viewer implements orthographic projection and depth buffering in JavaScript without a network service.

1. Split each nonzero class with a seeded permutation and reserve the first floor of one fifth. The split is by voxel after registration. It shares the scene and segmentation with fitting.
2. Fit four boxes and seven cylinders. Split the two connections into necks and wider rims. Estimate the two-level drive support from its visible width change. These constraints are specific to this scene.
3. Save analytic parameters and internal residual diagnostics. Convert the cylinders to 80-sided rings for mesh interchange. Keep metric analytic parameters as the source for regeneration.
4. Use test_geometry.py for circle recovery, degeneracy rejection, surface distances and directed edge pairing, positive signed volume and surface membership across eleven solids. A mock canvas smoke test exercised all three display modes.

~~~python
q=rng.permutation(cloud[cloud[:,6]==k,:3])
test.append(q[:len(q)//5])
train.append(q[len(q)//5:])
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Partial arcs | Iterative algebraic fit | parametric.py | circle(q) | 9-24 | NumPy
Robust extents | Percentile pair | parametric.py | bounds(q) | 26-27 | NumPy
Topology and supports | Axis constraints and contact heights | parametric.py | fit(groups) | 29-88 | NumPy
Surface distance | Finite cylinder and box | parametric.py | distance(p,obj) | 90-97 | NumPy
Residual statistics | Class minimum and RMS | parametric.py | evaluate(test,objects) | 99-108 | NumPy
Point sampling | Deterministic class split | parametric.py | run() | 110-127 | NumPy
Boundary tessellation | Closed triangle surfaces | solids.py | mesh(o) | 6-27 | NumPy
Metric conversion | Mesh and dimension export | solids.py | export(path,cloud=None) | 29-56 | Python
Interactive projection | Edit and render | geometry.html | edit(), draw() | 26-76 | Browser Canvas

Re-run validation after changing model assumptions. Exported edits have no automatic joint constraints. Future evaluation should use separate views and a bidirectional surface comparison.
