# Review pipeline

Run the README command with the original archive. ChatGPT supplied the interpretation and manually chosen interior samples. Python and NumPy perform geometric association. The script has no model or network dependency.

~~~python
def project(points, K):
    x,y,z = points.T.astype(float)
    # See review.py for validation and projection.
~~~

The actual selection expression is

~~~python
mask = orange&(u>=left)&(u<right)&(v>=top)&(v<bottom)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Camera projection | Forward-axis division and floor | review.py | project(points, K) | 14-20 | NumPy
Box intersection | Filter projected colors and summarize samples | review.py | process(a, view, out) | 22-45 | NumPy
Point records and depth agreement | Write labeled rows and compare synchronized depth | review.py | process | 46-66 | NumPy
Multi-view inventory | Read selected members and write candidate JSON | review.py | run(source, out) | 68-81 | Python

The three PLY files were reloaded and their row counts matched the JSON summaries. No semantic accuracy score follows from these checks. Next add independent region labels for validation.

## Local model execution

Ollama provides CUDA execution, the image encoder and language generation. The project creates a fresh request per view and validates normalized corner order before rendering. The response is untrusted data. The renderer escapes text and embeds local PNG bytes. The two offline unit tests check prompt separation and malformed rectangles.

~~~python
raw = infer((ROOT/f"scan_{view}.png").read_bytes())
results[view] = validate(json.loads(raw["message"]["content"]))
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Single-view prediction | Base64 image and fixed prompt | automated.py | infer(image) | 23-27 | Ollama
Corner inequalities | Reject inverted and out-of-range rectangles | automated.py | validate(result) | 29-36 | Python
Separate observations | Collect three responses | automated.py | main() | 38-65 | Python
Coordinate rescaling | Convert to SVG pixel bounds | render_local.py | report(root) | 5-30 | Python and SVG

Before using these boxes for 3D association, validate individual parts and perspective across views. Collect independently labeled views to measure localization error.


## Fusion execution guide

The entry point run(source) reads the three NPZ records from the original capture and the independent detector JSON. NumPy performs array operations and least-squares fitting. Custom rules constrain the solution to the observed orange horizontal assembly. A standard browser renders a self-contained depth-buffered point view without a CDN.

1. Check RGB compatibility and project camera samples with review.project. Only the projection helper is reused. The manual regions are never queried. Filter the observed color ratios and forward range below 3.6 m.
2. Fit the base separately in each view. Require sufficient front support and an observed width between 2.45 and 2.75 m along the main axis. The low height band and orientation are specific to this run.
3. Locate two dense X intervals in a slice 0.39 m above the base using 20 mm bins. Use the left housing end faces to estimate its top and assign the upper connector above it. The gap, left extension and right housing receive geometric hypotheses. This step assumes a fixed component ordering.
4. Calculate box support and suppress unsupported labels. Pool view-balanced positions and votes. Export labeled surfaces and comparison metrics. No shape completion is performed.

~~~python
ids=np.select([z<.006,x<left,x<a,x<b-.01,x<=right],[1,5,2,4,3],0)
supported=scores.max(0)>=.50
labels[~supported[labels]]=0
xyz,ids,seen=pool(points,views,labels)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Camera pixels | Forward-axis projection | review.py | project(points, K) | 14-20 | NumPy
Pose action | Quaternion matrix and color mask | fusion.py | load(z,i) | 6-20 | NumPy
Base frame | Plane height, edge and origin | fusion.py | align(p) | 23-41 | NumPy
Axial partition | Height slices and thresholds | fusion.py | split(q) | 49-62 | NumPy
Box evidence | Fraction inside compatible rectangles | fusion.py | vote(parts,uv,ids) | 64-77 | NumPy
Balanced reduction | Centroids and class histogram | fusion.py | pool(points,view,labels) | 79-95 | NumPy
Set overlap | Grid Jaccard coefficient | fusion.py | overlap(arrays) | 97-99 | Python
Cross-view decision | Threshold and export | fusion.py | run(source) | 117-155 | NumPy
Display | Millimetre quantization and depth buffer | viewer.py | render(out,xyz,ids,n,result) | 5-67 | JavaScript Canvas

Four tests cover view balancing and ties, majority, half-open pixel bounds and signed-grid overlap. A JavaScript smoke test with a mock canvas verified nonempty rendering, two-view selection and clearing the component selection. The viewer quantizes display coordinates to millimetres. Use the PLY files for numerical checks.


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
