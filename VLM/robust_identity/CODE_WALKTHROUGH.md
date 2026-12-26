# Code walkthrough

Run resolve.py as described in README. The archived integrated pipeline supplies capture decoding, camera and pedestal estimates, previous structured observations, geometry support and the local model adapter. NumPy performs pixel arithmetic. This module owns agreement, provenance checks, cross-view association and release rules.

1. collect_blind.py sends only the crop and transcription prompt to Ollama. Two variants and three seeds produce six readings per station. The scoring manifest is absent from prediction.
2. verify(patch) segments glyphs and compares templates. check_record(patch,record) checks source and request hashes before reuse. These checks assume trusted local response files.
3. evaluate(path) joins archived observations to the three captures. The gate enumerates every unordered pair to avoid a dependence on the first observation. It ignores model explanations and renders accepted pairs directly.
4. repeat(archive=MISSION) queries each RGB frame and a joint assessment for each seed. The new prompt is a stress test, so differences from archived predictions cannot be attributed solely to randomness. A contradictory proposal cannot override a missing part.
5. audit() tests the pre-repeat gate separately so a conservative final veto cannot hide a broken positive case. Only this evaluator assigns expected IDs. It writes validation.json.

~~~python
def combined(pixel,trials):
    a=vote(pixel,[t["original"] for t in trials])
    b=vote(pixel,[t["contrast"] for t in trials])
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Contrast and sampling | Threshold RGB, submit seeded requests | collect_blind.py | contrast, request, measure | 19–69 | NumPy, Ollama
Mismatch and margin | Rank template errors | strokes.py | scores, verify | 31–57 | NumPy
Canonical votes | Count matching IDs | policy_gate.py | canonical, vote | 7–18 | Python re
Spatial graph and coverage | Pairwise distances and shared station | policy_gate.py | decide | 21–61 | math, itertools
Paired variants | Verify requests and merge votes | resolve.py | check_record, combined | 9–29 | Python, pipeline
Repeated observations | Three single views and one joint call per seed | repeat.py | repeat | 6–49 | Ollama
Release intersection | Replay archived and repeated decisions | resolve.py | evaluate | 32–112 | Python
Control scoring | Perturb evidence and score fixed crops | validate.py | audit | 10–48 | Python

The 214855 report separates verified identity from unresolved coverage. See README for observed rates. A future study should compare full frames against component-specific crops under the same schema.
