# Autonomous inspection planning | Mission 01

This offline experiment selects camera positions for an anonymous pump candidate. Repeated geometry can coexist with weak component recognition. The planner therefore checks both evidence types before requesting another view. It never commands Go2.

## Run on Windows

From the repository root use Python 3.12 with NumPy. Keep the existing outputs/vlm/mission01/fusion/{fusion.json,assembly.ply}, task_planning/{plan.json,hierarchy.json}, visual_reasoning/review.json and referenced images. The ASCII PLY layout is the existing 12-line-header export. Selection uses the existing visual_nav HTTP client with local Ollama on 127.0.0.1:11542 and qwen3-vl:4b. Skip the first command to reuse recorded selections.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/inspection/inspect_plan.py
.venv/Scripts/python.exe -B src/scan_bim/inspection/report.py
.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/inspection
~~~

Open outputs/vlm/inspection/index.html and choose a component. inspection.json records shortlists, selected indices, projected visibility, prior camera positions, evidence gaps and completion gates. A new run replaces these derived files. No live sensors or evaluation poses are needed.

## Results

Base, pump casing and upper connector passed the provisional evidence screen. Three additional views were selected by the local model on the first run.

| Component | Azimuth | Elevation | Camera Z above pedestal origin | Projected fraction of known points |
|---|---:|---:|---:|---:|
| Drive housing | +45° | 20° | 0.926 m | 66.02% |
| Shaft or coupling | 0° | 0° | 0.616 m | 90.23% |
| Side connector | +15° | 20° | 1.105 m | 61.32% |

Six tests passed. A JavaScript smoke test exercised all three selectors. These percentages describe simulated reprojection of previously recorded points. They do not measure newly captured area, defects or full surface completeness. The side connector is sensitive to the 60% threshold because A scored 58.6%. The label rules may conflate the upper connector with a valve.

Identity is still open. Locate an independent identifier before assigning any result to Pump 01. The suggested drive view cannot guarantee a legible tag. All three elevations in pedestal coordinates exceed the recorded camera Z of about 0.16 m. No feasibility or path claim is made. Future work should constrain the candidate set by actual camera mounting, collision geometry and calibration, then evaluate new captures and refresh the fusion outputs.
## Recorded height comparison

report.py writes height_review.json and adds a checkbox to compare the model suggestions with a deterministic reranking at median recorded camera height. The alternative azimuths are +45, 0 and -60 degrees respectively. Visibility estimates are 65.08%, 92.71% and 42.44%. The camera must aim upwards for these alternatives. The mounting pitch and approach floor remain unverified.
