# Hierarchical task planning | Mission 01

The offline planner decomposes the objective of finding and documenting Pump 01 into candidate discovery, association, identity verification, inspection and reporting. It separates a visual observation from its earlier action suggestion. The earlier visibility contract was violated on all four recorded frames. The original observation and intent remain auditable.

## Run on the laptop

Use Python 3.12 from the existing repository virtual environment. The build consumes outputs/vlm/visual_reasoning/review.json and the four local PNGs it references. These observations contain prior spatial memory and projected image locations. The original camera images are verified and displayed. The second model pass receives structured text rather than image pixels. No SSH, ROS, Gazebo, model training or new download is needed.

For new selections, start the existing local Ollama instance at 127.0.0.1:11542 with qwen3-vl:4b. Use these commands at the repository root in PowerShell.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/task_planning/planner.py
.venv/Scripts/python.exe -B src/scan_bim/task_planning/hierarchy.py
.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/task_planning
~~~

Skip planner.py to re-render saved selections without inference. Generated files under outputs/vlm/task_planning are replaced when rerun.

| File | Purpose |
|---|---|
| plan.json | Ordered prior evidence, offered actions, selected question, original intent and conflict flag |
| hierarchy.json | Milestone dependencies, evidence tasks and first open gate |
| index.html | Standalone illustrated report |
| initial_trial.json | Original long-generation trial for comparison |

## Interpretation

SEARCH suggests examining another recorded view. COMPARE requests corroboration. INSPECT proposes a question on a provisional candidate. CLARIFY requires another check because the target or its association is uncertain. HOLD indicates a failed selection and never triggers motion. A supported observation does not imply that any proposed task was executed.

The second pass cannot independently verify the first model's description. In particular a mistaken visibility label can propagate. This demonstration supports one provisional candidate per episode. It has no identity verifier, physical action executor or authority to release an inspection report. Future work should ground asset identity in a readable tag or a registered inventory and validate the choices on held-out episodes.

## Local replay results

The initial long-form trial completed one of four selections. The final digit-selection run completed all four using local Qwen3-VL 4B. Preflight selected occlusion review, A shared-base comparison, B coupling review and C a nameplate check. The nameplate question belongs to the identity milestone. The first open gate is identity. Eight offline tests passed. These measurements concern output completeness on one replay, not model accuracy or actual inspection success.
