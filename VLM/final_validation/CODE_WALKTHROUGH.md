# Implementation walkthrough

Run mission.py from the project root using the commands and artifacts in README. The orchestration layer calls the existing algorithms without editing their source. It temporarily redirects output roots to the trial directory and restores them on exit. Use a single process per trial because module directory bindings are shared within a process.

1. sources() compares the project Python source inventory to protocol.json. fingerprint(data) reads only the required NPZ members, with pickle disabled. overlaps(a,b) rejects duplicates before inference.
2. process(data,run,model,live) uses integrated_vlm for D455 checks, planning and the initial decision. Development runs use recorded model calls. New trials request fresh local Ollama predictions. The robust_identity stage rechecks plate and spatial evidence. Component_grounding evaluates full scenes and matching close-ups with the existing union policy.
3. The orchestrator preserves the intermediate veto and the final coverage verdict. The inline call sequence includes the following steps.

~~~python
identity=resolve.evaluate(path)
if live:
    measure(data,parts,model)
verify.evaluate(path)
~~~

4. publish(run,s) links the reports. The separate scoring command checks trial inputs, model and protocol before comparing predictions to independently supplied annotations. Evaluation labels never enter mission.py.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Protocol fingerprint | Hash Python sources | mission.py | sources | 19–23 | pathlib, pipeline
Sample exclusion | Hash arrays and test set intersections | mission.py | fingerprint, overlaps | 26–44 | NumPy, zipfile
Paired sampling | Two seeds per protocol | mission.py | measure | 47–58 | Ollama, component_grounding
Decision composition | Replay or run isolated stages | mission.py | process | 61–98 | Python, local VLM
Trial registration | Guard reuse and persist verdict | mission.py | main | 101–135 | pathlib, JSON
Confusion counts and coverage | Match target and six labels | score_holdout.py | score | 7–39 | Python
Record binding | Check digest, model and input | score_holdout.py | main | 42–65 | Python
Failure cases | Duplicate, negative and incomplete fixtures | test_protocol.py | Tests | 14–60 | unittest

Ten synthetic checks and two development replays succeeded. Source digests do not pin the operating system, driver or NumPy. Future trials should record those separately and audit possible near-duplicate scenes.
