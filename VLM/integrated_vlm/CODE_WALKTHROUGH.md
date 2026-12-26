# Implementation guide

Run `.venv/Scripts/python.exe -Bu src/scan_bim/integrated_vlm/pipeline.py` from the repository root. Start in `main()`. The archive digest names the destination, while the Ollama model digest participates in each cache key. Using `--mode replay` skips the server and fails on a missing response.

## Data flow

1. `capture(path)` opens only the three named NPZ members, checks provenance and rejects repeated full images. The Go2 adapter validates intrinsics assumptions and RGB-D association, extracts candidate plate pixels and aligns the assembly. NumPy performs array operations. The project supplies masks and transforms.
2. `process(frames, model, dest)` reads each available plate using seeds 42, 71 and 173. Temperature is zero for the first trial and 0.4 thereafter. It imports the reliability function by file path to avoid a name collision with the navigation policy. Model failures cannot provide a positive plate vote.
3. The joint assessor computes component geometry and requests a structured visual review. Per-view reasoning receives only earlier matching station identifiers. It never consumes the joint result. The constrained planner resolves inconsistent intents. Its graph is provisional and never certifies identity.

~~~python
assessment = onboard.evaluate(dest,images,rows,clouds,model)
~~~

~~~python
obs = reason.observe(rgb,prior,model)
~~~

4. `reconcile(a, plan)` enforces the final rules. `detect(rgb, model)` uses a structured generate request with the automated detector prompt for exploratory boxes. A malformed box set is recorded separately. It cannot supply any missing joint visibility. `next_view(frames, result, a, model)` ranks projections only on reinspection. It returns a request, never a velocity.
5. `finish(dest,a,observations,plan,model,frames)` writes the JSON audit and renders HTML and Markdown. Inspect `result.decision` for the integrated outcome. The raw rationale in `assessment.vlm.reason` is untrusted. The eight counterfactual results live under `audit`.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Request equivalence | Model digest and canonical request hash | pipeline.py | Model | 28–52 | hashlib, Ollama
RGB-D association and local coordinates | Ordered stamps, pose rotation, median pixel | pipeline.py | capture | 55–88 | NumPy, onboard_io
Vote entropy and support | Three seeds and category summary | pipeline.py | process | 98–111 | reader, reliability policy
Grid ensemble and joint review | Dispatch aligned points and images | pipeline.py | process | 115–117 | onboard, robust, Ollama
Causal landmark association | Earlier views within 0.30 m | pipeline.py | process | 118–126 | NumPy, reason, planner
Normalized boxes | Image prompt and schema checks | publish.py | detect | 10–28 | automated, Ollama
Independent pair and decision | Consensus plus component and task gates | publish.py | reconcile | 31–54 | itertools, onboard_io
Projection utility | Mask selection and viewpoint ranking | publish.py | next_view | 57–69 | inspect_plan, NumPy
Counterfactual invariants | Perturb copies of evidence | publish.py | audit | 72–89 | copy
Evidence tables | Escape captions and embed PNGs | publish.py | render | 92–158 | html, base64
Integration | Graph, assessment and report serialization | publish.py | finish | 161–171 | hierarchy, json

## Verification

Run `.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/integrated_vlm`. Eight tests cover completion, a competing ID, repeated crops, short camera separation, missing geometry, model veto, a held task and cache separation. The recorded A and C raw intents disagreed with visibility. The planner used COMPARE and INSPECT respectively. New camera types require a calibrated adapter and new regression fixtures.



## Independent replay of V3.1

In the guided_20261222_214855 archive, ignore the legacy report when forming laptop inputs. The capture adapter reads the NPZ members. After inference compare the lab and laptop assessments using the same archive digest. The lab explanation named B incorrectly. On the laptop, reconcile in publish.py lines 31-54 excludes A and B even though the joint VLM proposed COMPLETE. Follow the actual accepted pair list when making asset claims. A separately generated comparison.html presents the two outcomes and the original plate crops. The contrast is a single test of repeatability, not an accuracy estimate.
The per-frame observer reported absent, visible, visible. Because the first observation contradicted projected evidence, no initial candidate entered the accepted set. All three planner events were CLARIFY. Even relaxing OCR case would leave the independent association gate unresolved.
