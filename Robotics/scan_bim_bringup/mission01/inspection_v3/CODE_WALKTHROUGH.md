# Evidence loop

navigate(dest,initial,route,draw,read,spin,stop,drive,capture,node,data,receive) stops for inference and capture. The simulator supplies images, lidar and IMU. The custom code checks association, votes, station separation and coverage. Ollama proposes motion with qwen3-vl:4b-instruct and uses qwen3-vl:4b for transcription and joint review.

~~~python
ctx["inspection_feedback"] = report.get("missing",[])
~~~

After three usable views with a plate pair, inspect the intermediate assessment. REINSPECT allows another observation if feasible. HUMAN_REVIEW and COMPLETE terminate the loop. The driver bundles diagnostics even after a motion exception.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Independent stations | Pairwise separation with newest view | assessment.py | groups | 11â€“18 | itertools, math
Joint coverage | Choose eligible triple and list gaps | assessment.py | assess | 21â€“47 | NumPy, onboard.evaluate
OCR agreement | Repeat and prioritize conflicts | assessment.py | read_plate | 48â€“61 | reader, Ollama
Feedback | Feed missing groups into next prompt | pilot.py | navigate | 82â€“106 | Python
Capture | Check provenance and reassess | pilot.py | navigate | 146â€“186 | NumPy, ROS
Time validity | Require advancing timestamps | pilot.py | startup | 208â€“243 | ROS clock

Use the README commands to reproduce the offline checks. The archived regression substitutes saved predictions. Validate new model calls and actual camera baselines in Gazebo.

## V3.1 progress monitoring

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Bounded idle count | Separate approach and inspection budgets | pilot.py | watchdog | 252–258 | Python
Traceability | Keep termination alongside coverage | pilot.py | navigate.finish | 84–96 | json

~~~python
if progress>station_best+.25:
    return 0,progress,None
~~~

## Recorded V3.1 run 214855

Read evidence.json, the three scan JSON records and report.json separately. The raw prose is retained for audit. Apply consensus to pairs of station dictionaries before attributing an ID.

~~~python
from itertools import combinations
from onboard_io import consensus
matches = [(x["label"], y["label"]) for x,y in combinations(rows,2)
           if consensus([x,y]) == "TAG_MATCH"]
~~~

Only scan_A and scan_C matched. The inspection path in pilot.py lines 152-193 invokes read_plate in assessment.py lines 48-61. The individual scans contained 224939, 253542 and 283729 D455 points respectively. These counts precede foreground filtering.
