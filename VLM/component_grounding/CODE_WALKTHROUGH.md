# Code walkthrough

The goal is to localize ambiguous component votes while retaining prior identity safeguards. Run the scripts in README order. The integrated pipeline checks D455 calibration and association. The existing pump_review fusion module proposes geometry via split. NumPy performs array operations and Ollama runs local multimodal inference. This directory owns the evidence protocol and the new coverage decision.

1. regions(data) builds an aligned cloud and one set of boundaries per archive. It reuses the material filter in capture order, paints projected pixels magenta, and sends unlabeled bounds in centimetres. The selected role is withheld. The descriptions assume a particular orientation.
2. predict(image,question,seed) requests a letter. zoom(image) uses the project encoder's unfiltered RGB PNG format and a 130-pixel margin. infer(image,seed) asks for a role name using that crop without dimensions. Different input framing and prompts make this a protocol comparison, not a pure scale ablation.
3. evaluate(path) regenerates both inputs and checks the archive, model, image hashes, questions, seeds and prior frames. Local logs are trusted, unauthenticated artifacts. A partial input raises an error. Read the console before using older output files.
4. roles(clusters) checks relative geometry without using the cluster keys as expected answers. qualify applies the rule in MATH_EXPLANATION. The pair filter is run independently for each protocol.

~~~python
def paired(field):
    good=[v for v,x in item["views"].items() if x[field]]
    return [[a,b] for a,b in combinations(good,2) if math.dist(cameras[a],cameras[b])>=.35 and common[a+"+"+b]>0]
~~~

5. release(prior,parts) allows resolution of the specific prior coverage veto. Identity conflicts, missing repeats, association failures and explicit review requests remain blocking. render writes a local HTML sheet with embedded pixels. The original decision is preserved.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Initial per-view baseline | Segment each cloud and query a crop | probe.py | crops, infer, collect | 13–64 | NumPy, Ollama
Pooled segmentation and percentiles | Align, group and project | relations.py | regions | 15–44 | NumPy, fusion
Full-frame labels | Decode roles and save trials | relations.py | predict, collect | 47–71 | Ollama
Matched crop | Decode overlay and recrop | closeup.py | zoom, collect | 7–32 | NumPy, zlib
Relative placement | Sort and compare spans | topology.py | roles | 5–29 | NumPy
Protocol union | Require geometry and a pair | topology.py | qualify | 32–33 | Python
Evidence intersection | Match records and intersect voxel sets | verify_parts.py | evaluate | 23–83 | Python, NumPy
Prior safeguards | Require identity and complete evidence | verify_parts.py | release | 10–20 | Python
Counterfactuals | Negative cases and Boolean combinations | test_release.py | ReleaseTests | 5–46 | unittest

See README for results and known limitations. Preserve both failed and accepted trials when adding new scenes.

