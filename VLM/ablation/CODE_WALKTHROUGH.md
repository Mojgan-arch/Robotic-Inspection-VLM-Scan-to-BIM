# Evaluation implementation walkthrough

Follow README for execution. The inference scripts use the existing Python HTTP client to query local Ollama. Only the scoring process opens rubric.json. No evaluation truth or reviewer records are sent to the model.

1. experiment.payload(image,prior,arm) holds the image and decoding settings constant. A cyclic shift gives each arm one first query per view across the four views. The response code and prompt hash are logged. The spatial context is fixed from earlier observations and does not evolve with a new trial's predictions.
2. projection.run() compares the same memory and guide prompt with a null coordinate against an existing geometric projection. This is post hoc. The current frame's cached classification is excluded.
3. score.paired(rows,ref) rejects incomplete pairs and image digest differences. Python computes agreement and percentage-point deltas. The model is not retrained.
4. report.gate_replay(ref,use_memory) calls the existing planner branch on archived observations. The control removes the prior landmark, projection and accepted association history together. The measured outcome is transition agreement. No physical navigation is inferred.
5. The fusion, threshold and viewpoint comparisons reuse upstream summaries. The geometry baseline takes the top ranked option from each recorded shortlist. The model choice uses its stored index.
6. readiness.assess(parts,records,folder,episode) checks the required component set, review references and hashes. The output is a post-run assessment. Rebuilding the report preserves the historical plan.

~~~python
if not use_memory:
    r["prior"]["landmarks"]=[]
    r["review"]["expected_x"]=None
~~~

~~~python
missing=sorted(p["name"] for p in parts if not p["supported"])
pending=sorted(known-verified)
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Two binary factors | Construct paired prompts | experiment.py | payload | 20-30 | Python
Balanced order | Rotate four arms | experiment.py | run | 33-57 | Ollama
Projection intervention | Compare null and recorded location | projection.py | run | 6-29 | Ollama
Paired outcomes | Count matches and calculate contrasts | score.py | paired | 11-34 | Python statistics
Threshold sensitivity | Evidence and view omission | score.py | screens | 37-43 | Python
Candidate comparison | Extract visibility and novelty | score.py | compare_views | 46-58 | Python
Voxel IoU change | Aggregate saved overlap values | score.py | score | 61-93 | Python statistics
Gate ablation | Replay with association disabled | report.py | gate_replay | 10-21 | task_planning
Secondary pairing | Validate repeated images | report.py | secondary | 24-32 | Python
Camera means | Aggregate and render | report.py | build | 35-77 | Python HTML
Set difference | Track unreviewed components | readiness.py | assess | 9-34 | Python hashlib

The saved report covers 24 calls and four views. Seven tests exercise isolation, pairing, missing answers, view omission, gate behavior and synthetic evidence validation. Future trials should add independent mission-level replication.
