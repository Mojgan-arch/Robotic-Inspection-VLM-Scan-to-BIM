# Replay implementation

Run validate.py from the root as described in README.md. Python zipfile reads saved predictions. hashlib associates the archive with cached geometry. The custom consensus function checks identity. The offline verdict function applies conservative completeness rules and the report lists the supporting views. No new model calls occur.

~~~python
identity = consensus(rows)
if identity=="HUMAN_REVIEW" or vlm.get("action")=="HUMAN_REVIEW":
    return "HUMAN_REVIEW"
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Pair distances | Compare camera and pedestal positions | mission01/go2_inspection/onboard_io.py | consensus(rows) | 60-70 | math
Boolean coverage | Gate model and geometry | validate.py | verdict(rows, parts, vlm) | 12-21 | Python
Archive association | Match stored digest | validate.py | run(path) | 24-30 | hashlib
Controlled evidence changes | Compare expected and actual decisions | validate.py | run and case | 32-47 | itertools
Independent summaries | Enumerate onboard pairs and separate fixed observations | validate.py | run | 48-52 | Python
Audit output | Write structured and human-readable evidence | validate.py | run | 53-72 | JSON

The expected outcomes are policy specifications. Independent image validation remains future work.
