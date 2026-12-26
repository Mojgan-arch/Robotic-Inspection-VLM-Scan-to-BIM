# Independent validation and final VLM integration

This offline entry point joins inspection, identity checks and localized component verification. It keeps development replays separate from new trials and reviewer annotations. The verdict measures simulated visual coverage only. No robot commands or formal approvals are issued.

## Laptop execution

Use the repository root, the existing virtual environment, NumPy and the sibling modules in protocol.json. The default development replay needs the V3.1 archive in outputs/robotics/unitree_go2, integrated_vlm response cache, robust_identity readings and repeats, and component_grounding relations and close-up measurements. It does not start the model.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/final_validation/mission.py
.venv/Scripts/python.exe -B src/scan_bim/final_validation/test_protocol.py
~~~

For a new trial use the existing local Ollama installation, the pinned qwen3-vl:4b digest and an untouched capture. Replace the example archive path.

~~~powershell
.venv/Scripts/python.exe -Bu src/scan_bim/final_validation/mission.py --new "D:/captures/onboard.zip"
~~~

The outputs/vlm/final_validation/<archive digest> directory contains the archived input, prediction.json, index.html and detailed stage artifacts. Only trust reports with state FINISHED. New runs reserve a directory before inference and refuse reuse. Preserve failures and investigate them separately. Run one command at a time. Never refresh the lock to make a failed trial pass.

## Lab acquisition and review

Use isolated Gazebo only. In mission01/inspection_v3_1 start fresh guided.sh model, start, mapping and view sessions as described in the V3 documentation. Require a stable dry check before a live simulation. Preserve the printed live onboard.zip with scan_A, scan_B and scan_C RGB-D records. Record every attempt, including navigation failures without those records, in a separate acquisition log. The scorer covers registered inspection attempts only.

Predefine a new target run and negative cases such as a different tag or missing component coverage. Keep the configuration fixed within each case. A repeat on the same simulated layout tests repeatability only. Have a separate reviewer annotate raw captures before seeing predictions. Copy labels.template.json outside the capture directory, one object per trial. Fill the lowercase archive SHA-256, reviewer identifier, independent_capture attestation, Boolean target for P-01 and six Boolean visible flags. Require clear evidence in two distinct views for each part. Refer disputed cases for adjudication before scoring. Include all prespecified trials. Do not copy model outputs into labels.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/final_validation/score_holdout.py "D:/review/labels.json"
~~~

Evaluation writes a separate evaluation_<labels digest>.json. Empty denominators are null. An unfinished registered prediction counts as no completion and gets no identity or part credit. Report unfinished counts alongside rates. Exact fingerprints detect direct reuse but cannot detect every transformed copy. Local artifacts and reviewer attestations are trusted. Freeze a new version for future changes and test on new scenes.

## Evidence available

Development replays 214855 and 024105 each reached COMPLETE with six covered parts under the existing union policy. Both lack full agreement between protocols. Ten unit tests passed. The CLI rejected a duplicate ZIP and an archive missing B. There are zero independently labeled holdouts here. Fresh inference on a new capture remains untested. No independent accuracy estimate is available.
