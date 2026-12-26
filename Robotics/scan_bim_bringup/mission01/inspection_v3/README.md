# Stage 16 | Closed-loop Go2 inspection V3

The goal is to turn incomplete coverage into a request for another independent camera station. Stage 15 is documented separately under navigation. V2 remains available unchanged.

## Laptop

From this source directory use the existing Python environment and NumPy. Run python -B -m unittest, python -B regression.py and python -B pack_guided.py. Regression uses the prior wall onboard.zip and onboard_20261222_024105.zip in Downloads/Telegram Desktop. The packer reads spatial memory and the tagged hall from outputs/vlm and removes observer cameras. Install the resulting inspection_v3 folder beside inspection_v2 under mission01 on the lab PC.

## Lab only

Use isolated Gazebo with the stock Go2 controller, ROS Jazzy and the existing local Ollama installation. Mount Data first. Start fresh terminals in the installed inspection_v3 directory. Run one command per terminal in order. Skip the first if the correct server is already active. Leave services running.

~~~bash
bash guided.sh model
bash guided.sh start
bash guided.sh mapping
bash guided.sh view
bash guided.sh dry
~~~

Require stable standing at the initial spawn, STARTUP READY, a plausible proposal and DRY_NO_MOTION. Only then run bash guided.sh live in terminal five and type SIM. Ctrl+C interrupts. Never connect hardware. A turn or check has no green translation segment.

Collect the printed outputs/robotics/unitree_go2/guided_TIMESTAMP/onboard.zip. Preserve status.json, report.json if available, intermediate assessments, RGB-D scans, choice records and travel logs. Check assessment.frames for the actual selected stations when D is used. The existing laptop A/B/C reader uses only the first three labels. Live coverage concerns simulated evidence only.

## Development evidence

24 tests passed locally. The archived replay flagged the wall frame and reproduced TAG_MATCH and COMPLETE using saved model labels and recomputed geometry. No fresh autonomous arrival has been verified. A fourth view needs remaining aisle space and a valid VLM choice. Next run repeated fresh starts and test a deliberately obscured plate independently.

## V3.1 lab update

Install inspection_v3_1.zip as the sibling inspection_v3_1 directory. Use the same commands from that directory. Run 210829 captured only scan_A. The log matches a progress stop before dispatch at step 38. The original status overwrote the cause. The new status separates termination from coverage. All 25 laptop tests passed. Validate the second station in a fresh simulation before claiming autonomous completion.

## Recorded V3.1 run 214855

Input in the repository is outputs/robotics/unitree_go2/onboard_V3_1_COMPLETE_20261222_214855.zip. The unmodified archive contains 120 entries. Checks at decisions 35, 41 and 49 produced scan_A, scan_B and scan_C. RGB images, point timestamps, plate hashes and metadata matched across the recording. The simulator returned TAG_MATCH and COMPLETE for visual coverage with no formal approval.

The raw joint explanation incorrectly attributed the pair to A and B. The strict OCR vote accepted A and C only. B produced F-01 three times despite a visually legible P-01. The format filter discarded those outputs. Every component passed all 64 grid shifts. The weakest median overlap was 33.82 percent for shaft_or_coupling. A fourth observation was unnecessary, so recovery using a fourth view remains untested in this run.

Recheck from the project root using the existing Python environment and local Ollama.

~~~powershell
.venv/Scripts/python.exe -Bu src/scan_bim/integrated_vlm/pipeline.py outputs/robotics/unitree_go2/onboard_V3_1_COMPLETE_20261222_214855.zip
~~~

Compare the generated report with lab_audit.json in the same archive digest directory. The laptop does not drive the robot or receive evaluation truth.
