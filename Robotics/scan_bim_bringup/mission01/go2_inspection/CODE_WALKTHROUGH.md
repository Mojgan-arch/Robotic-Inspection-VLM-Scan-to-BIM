# Implementation walkthrough

Run mission.sh as described in README.md. The shell selects the existing ROS installation. Gazebo supplies dynamics and D455 observations. The launch script generates a temporary world directory with a mesh link. The original scene stays unchanged.

1. pack.py removes stationary observer models and packages the original controller dependencies, camera-only scene and review tools. The numerical tests use NumPy.
2. bypass.main(inspection=True) checks the active launch, takes a preflight frame and waits for operator confirmation. The existing route and controller stop at C. The node shuts down before model calls.
3. locate(a) pairs RGB and points from the same simulated instant. The custom code limits candidate pixels to the fitted pedestal. The portable reader sees only the patch and transcription instructions. No requested number enters the OCR prompt.
4. analyze(dest, ocr=read, infer=api) rejects mixed stations and repeated RGB images. evaluate(dest, images, rows, clouds, infer=api) asks Ollama to inspect full RGB frames and returns a constrained visual decision. A schema error leaves the capture available for a retry.
5. bundle(dest) stores raw and derived evidence together. The history remains separate from the new inspection.

```python
if contact=="HUMAN_REVIEW" or not agreement:
    action = "HUMAN_REVIEW"
elif action=="COMPLETE" and (contact!="TAG_MATCH" or not coverage):
    action = "REINSPECT"
```

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| World selection | Exclude observers | pack.py | build | 11-31 | XML |
| Path tracking | Project lookahead | ../bypass.py | follow | 308-319 | Python |
| Synchronized capture | Camera stamp and frame constraints | ../bypass.py | capture | 175-254 | ROS 2 |
| Depth association | Rotation and surface limits | onboard_io.py | locate | 27-57 | NumPy |
| Two-view match | Distances and tags | onboard_io.py | consensus | 60-70 | Python |
| Coverage | Shared cells and visual decision | onboard.py | evaluate | 16-57 | NumPy and Ollama |
| Episode consistency | Frame order and hashes | onboard.py | analyze | 60-95 | Python |

Six onboard checks passed on the laptop, including an archived negative replay. Six legacy route tests passed. The next validation is an actual tagged Gazebo episode with no observer sensors.

## Offline replay implementation

Run audit_capture.py as described in README.md. Python zipfile checks CRCs and inner copies. NumPy loads only numeric and string arrays without pickle. locate(a) reconstructs the original aligned observations. evaluate receives a callback returning the stored response so model sampling cannot confound the grid experiment. The script checks exact reproduction before computing variant metrics and writes separate outputs.

```python
for k in ("geometry","tag_status","visual_disposition"):
    if original[k]!=d[k]:
        raise ValueError("Replay mismatch: "+k)
```

### Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Grid phase | Shift before camera voting | robust.py | measure | 7-15 | NumPy and fusion |
| Support limits | Cell count and shared fraction | robust.py | passed | 18-19 | Python |
| Sensitivity | Replay and aggregate 64 origins | audit_capture.py | replay | 18-69 | Python and NumPy |
| Evidence display | Side-by-side percentages | audit_capture.py | render | 72-95 | HTML |

The archived run reproduced exactly. Five classes passed at all offsets and the base passed at 60. The audit never writes back to the original archive. Future work should test repeatability on unseen acquisitions.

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
