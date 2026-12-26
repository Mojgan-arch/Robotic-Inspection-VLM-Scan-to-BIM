# Hierarchical planning walkthrough

Run the README commands after the visual reasoning replay. This pipeline reads the earlier JSON and checks image digests on disk. It neither consumes evaluation poses nor publishes robot commands.

~~~mermaid
flowchart TD
    G[Document Pump 01] --> F[Find a candidate]
    F --> M[Associate observations]
    M --> I[Verify identity]
    I --> E[Inspect components]
    E --> R[Release report]
    O[Recorded evidence] --> B[Branch gate]
    B --> V[Qwen selects an offered subtask]
    V --> A[Validate and retain as a proposal]
~~~

1. branch(row,accepted) uses current visibility and memory projection. It excludes the raw intent from control flow. A mismatch remains available for diagnostics.
2. choose(facts,allowed,infer) sends a text-only request to the existing Ollama client. Qwen3-VL receives the current relation, missing evidence, allowed tasks and prior task history. The model selects a digit indexing the supplied questions. Python checks exact membership after trimming whitespace. The question text comes from the fixed QUESTIONS dictionary. Local generation uses the Qwen chat delimiters and a 12-token budget. Changing model families requires revisiting this prompt.
3. plan(rows,infer) checks view ordering and landmark support. It records proposals separately from accepted visual observations. Invalid outputs lead to HOLD. No child is marked executed.
4. hierarchy(events) groups proposed checks under milestones. Candidate-level visual checks can be proposed before identification. The identity gate blocks asset-specific completion.
5. build() verifies stage consistency and renders a standalone HTML file with the archived images. The evidence graph is also exported as JSON.

~~~python
if len(known)!=1 or not accepted.intersection(known[0]["views"]):
    return "CLARIFY"
~~~

~~~python
if task!="HOLD" and task not in TASKS[stage]:
    raise ValueError("Invalid task membership")
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Association and ambiguity | Earlier support and residual gate | planner.py | branch | 19-36 | Python
Finite choice | Index selection and validation | planner.py | choose | 52-66 | Ollama and Python
Temporal ordering | Replay, restrict repeats, log mismatch | planner.py | plan | 69-94 | Python
Data binding | Image digest verification | planner.py | run | 97-104 | hashlib
Precedence relation | Supported, ready and blocked states | hierarchy.py | hierarchy | 6-36 | Python
Replay correspondence | Recheck branches and assemble cards | hierarchy.py | build | 39-69 | Python and HTML

Tests exercise temporal isolation, geometric boundaries, contradictory intent, missing evidence, dependencies and refusal of invalid outputs. See README for the measured run and limits.

## Local replay results

The initial long-form trial completed one of four selections. The final digit-selection run completed all four using local Qwen3-VL 4B. Preflight selected occlusion review, A shared-base comparison, B coupling review and C a nameplate check. The nameplate question belongs to the identity milestone. The first open gate is identity. Eight offline tests passed. These measurements concern output completeness on one replay, not model accuracy or actual inspection success.
