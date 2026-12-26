# Robust fusion and mission validation – Code Walkthrough

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../CODE_WALKTHROUGH.md).

## Phase64 integration

1. ensemble(points, views, labels) checks three finite input views. It invokes the existing fusion.pool camera voting on translated temporary coordinates. Original ranges and class assignments are preserved.
2. summarize(samples, centered) checks all 64 entries. evaluate(dest, images, rows, clouds, infer=api, robust_mode=True) retains the legacy geometry for the model and records phase statistics separately under support. The deployed decision and HTML use the robust gate.
3. compare(path, tagged) reconstructs observations and explicitly freezes model responses between policy variants. It checks exact reproduction of the tagged baseline. The untagged stress test uses a mock response. See README.md for measured outcomes and independent validation plans.

```python
coverage = all(a[k]=="VISIBLE" and (support[k]["supported"] if robust_mode else passed(p))
               for k,p in parts.items())
```

### Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Majority and median | Per-class decision | robust.py | summarize | 22-30 | NumPy |
| Cartesian grid | Enumerate 64 phases | robust.py | ensemble | 33-40 | itertools and NumPy |
| Policy comparison | Matched responses | validate_missions.py | compare | 15-51 | Python and NumPy |
| Reporting | Per-class counts and ratios | validate_missions.py | main | 54-76 | HTML and JSON |
