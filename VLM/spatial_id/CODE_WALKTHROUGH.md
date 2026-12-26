# Implementation walkthrough

Run identify.py from the repository root as in README.md. Python handles archive IO and provenance. NumPy performs projection arithmetic and distance reduction. IfcOpenShell reads the pinned IFC and resolves placements. Custom code chooses the anchors, gates and mapping between six labels and eleven ordered solids.

1. observe(archive) recomputes the assisted verification audit and checks default review records. Observations and labels are fixed before reference access.
2. main() checks the reference digest and obtains four anchors. rank(xy, anchors) receives no target argument. The distractor test selects P-02 when it is closest.
3. compare(clouds, labels, solids) calls surface(points, solid) for the winning asset. The mapping assumes the original profile order, metric units and local positive Z extrusion. Revisit these assumptions for another revision.
4. report(data) renders the map and links metrics and images. Simulation success and reviewer completion remain distinct fields. One simulation passed and reviewer completion remained open.

```python
ranked = sorted(distances, key=lambda k: np.median(distances[k]))
best = ranked[0]
gap = min(float(min(distances[k] - distances[best])) for k in ranked[1:])
```

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Inverse pose | Nominal edge coordinates | identify.py | observe | 22-34 | NumPy and fusion |
| Robust selection | Median, spread and margin | identify.py | rank | 37-48 | NumPy |
| Surface distance | Extruded profiles | identify.py | surface | 51-60 | NumPy and IfcOpenShell |
| Support | Per-group inlier fractions | identify.py | compare | 63-74 | NumPy |
| Placement and decision | Reference anchors and target comparison | identify.py | main | 77-102 | IfcOpenShell |
| Plan projection | SVG coordinates | report.py | report | 1-20 | Python and SVG |

Tests exercise alternate identity, ambiguity, long range, inconsistent observations, missing views and analytic distances. Further work should test common-mode drift against independently surveyed positions.
