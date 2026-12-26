# Multi-view semantic fusion – Code Walkthrough

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../CODE_WALKTHROUGH.md).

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


