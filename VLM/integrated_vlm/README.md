# Final integrated VLM inspection

This laptop workflow turns one recorded Go2 inspection into a traceable visual coverage report for Pump 01. It keeps the original mission, older reports and validation labels outside the inference inputs.

## One command

From the repository root in Windows PowerShell run

~~~powershell
.venv/Scripts/python.exe -Bu src/scan_bim/integrated_vlm/pipeline.py
~~~

The default input is `~/Downloads/Telegram Desktop/onboard_20261222_024105.zip`. Append a quoted ZIP path to select another compatible mission. Use trusted archives containing exactly one each of `scan_A.npz`, `scan_B.npz` and `scan_C.npz` with the Go2 D455 metadata. Each station must belong to the same episode and timestamps must increase. No manual extraction is needed.

Dependencies are the project Python environment, NumPy, the existing Go2 inspection and scan_bim modules, and local Windows Ollama with `qwen3-vl:4b` in `weights/pump_vlm`. Set `VLM_HOME` to relocate that runtime. The wrapper can start a loopback server on port 11542 and stops only the server it starts. Allow time for model loading and individual camera reviews.

Mode | Behavior
---|---
Default auto | Check the local model and reuse completed responses for identical requests and model digest
`--mode fresh` | Request every prediction again and refresh successful cache entries
`--mode replay` | Recompute geometry, plans, rules and reports from cached responses without starting Ollama

## How to read the output

Open the printed `outputs/vlm/integrated_vlm/<archive SHA-256>/report.html`. The image cards are embedded. `REPORT.md` contains the decision tables. `report.json` includes the raw joint proposal, candidate boxes, station poses, causal memory, task graph, individual plate readings, cache provenance, counterfactual checks and any next-view request. Use `result.decision` as the final disposition. A new successful run of the same archive replaces these reports. A nonzero process exit means no new report should be assumed valid.

~~~mermaid
flowchart LR
  A[Three onboard RGB-D frames] --> B[Blind OCR and spatial pairing]
  A --> C[Local geometry and joint review]
  A --> D[Prior views and visual reasoning]
  D --> E[Constrained tasks]
  B --> F[Decision]
  C --> F
  E --> F
  F --> G[Archive, review or request another view]
  G --> H[Report and fault checks]
  A --> I[Exploratory component boxes]
  I --> H
~~~

## Scope

This is an offline inspection of existing evidence. The planner analyzes recorded observations and proposes additional evidence only when needed. It cannot certify autonomous arrival, physical reachability, mechanical health or operational safety. The reports link to previously generated ablation, multi-scenario and uncertainty studies. Those independent experiments remain separate from mission evidence. The workflow sends no robot commands and requires no ROS session. New image acquisition requires the lab.

See [Mathematics](MATH_EXPLANATION.md) and [Implementation](CODE_WALKTHROUGH.md). Next validate on independently labeled episodes with distractor pumps and view loss.

## Measured example

The local Qwen3-VL 4B run on onboard_20261222_024105 yielded COMPLETE for simulated visual coverage. Each of B and C gave P-01 in all three trials. A gave lowercase p-01 three times and failed the exact transcription policy. Thus the raw joint statement about all views overstates ID evidence. All six groups passed the geometry and visibility gates. The base passed 60 of 64 shifts and the remaining groups each passed 64. The planner compared the shared base, checked the coupling and requested a plate check in that order.

Removing any single component support record or retaining at most one accepted plate yielded REINSPECT in seven controlled cases. Injecting an ID conflict yielded HUMAN_REVIEW. These are policy tests on copies of one episode. They do not estimate generalization. Eight unit tests also passed.

The first exploratory chat detector exhausted 6,144 tokens on A. The integrated detector now uses constrained JSON generation with a 1,200-token budget. Open the disclosure under a station in the HTML report and select a component to see its proposed box. Candidate names may be inconsistent across views. Only the six predefined joint categories participate in the coverage test.

The constrained detector returned pump for A, B and C with 5, 5 and 4 proposed boxes. The HTML contains 14 region overlays and six image cards or crops. A server-free replay of all 19 requests produced identical report JSON after removing the per-call cache flags.


## Independent replay of V3.1

Run the standard command with the explicit path outputs/robotics/unitree_go2/onboard_V3_1_COMPLETE_20261222_214855.zip. The filename records the robot verdict. The lab confirmed A and C. The independent laptop run accepted only C and the identity gate returned REINSPECT. The joint laptop model proposed COMPLETE even though its statement about plate agreement contradicted the strict transcriptions. Both runs reported all six groups visible. Keep lab_audit.json and the separate comparison.html alongside the generated report. The comparison is a snapshot of this evaluation and is not regenerated by the standard command. Test camera angle, lighting and typography on independent episodes before revising the ID policy.
