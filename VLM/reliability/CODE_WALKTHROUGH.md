# Reliability implementation guide

Run the commands in README.md in order. sample.py verifies the archived pixels and model identity before the existing local reader performs fresh inference. No scene ID or reference label enters the prompt. Python standard-library code handles provenance, reduction and rendering. Ollama runs Qwen3-VL. The existing active_perception reader validates transcription completion.

1. For each of 17 PNGs, reuse the archived baseline and store two seeded trials separately. Keep incomplete generations as ERROR. Stop on transport failure so a broken server cannot produce a complete-looking experiment.
2. summarize(results,source,sha,minimum=2) computes support and entropy. Conflicting IDs override numerical agreement. No normalization turns fragments into IDs.
3. decide(a,b,target) checks provenance before accepting two matching views. A derivative shares its parent camera ID. Giving the policy different requested targets does not trigger a new inference.
4. Only the evaluator attaches fixture labels and compares decisions with the prior 40 cases. The policy reads only result states, accepted IDs and provenance. The synthetic block has separate storage and never contributes to measured performance.
5. The self-contained HTML embeds all PNGs and results. Its threshold selector switches precomputed outcomes. CSV exports retain the two-vote default.

~~~python
if any(x["conflict"] for x in present):
    return "HUMAN_REVIEW"
if len(present)<2 or a["source"]==b["source"] or a["sha"]==b["sha"]:
    return "REINSPECT"
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Source consistency | Match SHA-256 | sample.py | load(key) | 15-20 | hashlib
Controlled sampling | Pin digest and override decoding parameters | sample.py | collect and infer | 23-56 | Python and Ollama
Categorical variable | Separate errors and invalid labels | policy.py | outcome(r) | 7-13 | re
Entropy and support | Count status codes and enforce veto | policy.py | summarize | 16-27 | Counter and math
Paired identity | Require distinct observations | policy.py | decide | 30-40 | Python
Confusion counts | Ratios with undefined denominators | policy.py | ratio and metrics | 43-53 | Python
Measurement design | Match two calls to each baseline | evaluate.py | trials() | 10-27 | JSON
Ground truth | Compute fixture ID only during evaluation | evaluate.py | expected(key) | 30-32 | Python
Selective risk | Evaluate threshold on cases | evaluate.py | measure(rows,cases,minimum) | 35-54 | Python
Protocol separation | Save statistics and CSV | evaluate.py | run() | 57-83 | csv and JSON
Failure sensitivity | Inject six patterns per threshold | stress.py | stress() | 5-27 | Python
Threshold comparison | Render three decision tables | report.py | render(result) | 6-54 | HTML and JavaScript
Invariants | Exercise vetoes, undefined metrics and failure cases | test_policy.py | Reliability | 10-58 | unittest

See MATH_EXPLANATION.md for units and assumptions. The README records the measured scope, including limitations of the mixed protocol.
