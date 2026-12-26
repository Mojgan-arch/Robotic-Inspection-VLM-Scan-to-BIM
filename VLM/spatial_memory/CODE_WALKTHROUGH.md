# Spatial memory implementation walkthrough

Run the README build, tests and optional replay in order. Python zipfile reads a fixed episode. NumPy performs registered depth projection. The existing Qwen detections supply candidate labels. The custom code owns time filtering, association, grid entry counts, retrieval and presentation. No Gazebo truth, pump target coordinate or future detection is supplied to the model.

1. build(archive) checks the source PNG bytes and stores a SHA-256 reference. Image-to-decision matching relies on the existing named replay files. The archive is not modified.
2. landmark(data, parts) samples depth only for visible pump hypotheses. clusters(views) groups estimates and preserves all supporting view IDs. A negative image does not erase earlier observations.
3. snapshot(memory,t) rebuilds the track and landmarks through the cutoff. context(memory,t,x,y,yaw,allowed) requests a strictly earlier snapshot. The last six distinct cells are ordered by last observation.
4. report(m) embeds stage-specific snapshots and images in HTML. The stored contexts are inspectable independently. Query mode reloads memory.json without opening the ZIP.
5. decide(memory, key, infer=api) verifies the current image digest and uses the existing policy validator. A mock HTTP function tests prompt boundaries. The real API runs only when explicitly replaying a view.

~~~python
past=snapshot(memory,t-1)
result=recall(past,x,y,yaw,allowed)
~~~

Before B, the prompt contains preflight and A identifiers and one earlier candidate. Before C the candidate incorporates A and B. Both real local replays proposed INSPECT. The six regression tests cover entry counting, time filtering, spatial separation, restricted retrieval, model prompt content and invalid image binding. Extending to live control requires session alignment and fresh sensor constraints.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Grid indexing and visits | Quantize and count transitions | memory.py | cell, visits | 13-26 | Python
Pinhole and quaternion | Depth to nominal surface | memory.py | landmark | 29-53 | NumPy
Spatial association | Pairwise gate and median | memory.py | clusters | 56-69 | NumPy
Directional novelty | Project, deduplicate and rank by distance | memory.py | recall | 72-84 | Python math
Data binding | Read timestamps and camera metadata | memory.py | build | 87-115 | Python and NumPy
Causal cutoff | Rebuild prior observations | memory.py | snapshot, context | 118-129 | Python
Temporal display | Build per-view payloads | memory.py | report | 132-145 | Python
Planar display | Project route points | viewer.html | show | 16-35 | SVG and JavaScript
Policy input | Attach historical context | replay.py | decide | 10-20 | Python and Ollama
