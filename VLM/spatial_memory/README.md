# Semantic spatial memory | Mission 01

This offline module gives an image policy a record of places visited and previously observed equipment. It operates on one recorded simulator episode. It has no ROS publisher, actuator access or evaluation truth input.

## Reproduce from the Windows repository root

Use Python 3.10+ and NumPy in the project virtual environment. The build reads the original bypass_20261221_015443.zip from Downloads/Telegram Desktop by default. Override with --archive followed by the full ZIP path. It reads travel.csv and the four PNG/NPZ pairs directly, without extracting. Keep the existing outputs/vlm/navigation/preflight.png, navigation/20261221_124709 decision JSON files, mission01/scan_A.png through scan_C.png and mission01/qwen3_vl/detections.json. Each archived PNG must match its project copy.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/spatial_memory/memory.py
.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/spatial_memory
.venv/Scripts/python.exe -B src/scan_bim/spatial_memory/memory.py --query 4 8 0
~~~

Open outputs/vlm/spatial_memory/index.html locally. Select preflight, A, B or C to see the estimated track up to capture, the recorded image and the original policy suggestion. The report embeds the data. The camera markers use capture poses. Preflight precedes the first travel sample. The final view excludes motion after C. The persistent memory.json includes the entire track and image references. contexts.json contains strictly prior information for each frame. Query arguments are nominal x and y in metres and yaw in radians. A query uses the full episode and does not issue instructions to the robot.

## Optional model replay

With local Ollama on 127.0.0.1:11542 and qwen3-vl:4b available, use the existing visual_nav policy and HTTP client. The replay sends one current image plus historical metadata. It excludes the current frame's cached decisions and later observations.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/spatial_memory/replay.py C
~~~

The proposal_C.json file records the supplied memory and the new proposal separately from the original viewer suggestions. Rebuilding replaces the derived files. No live obstacle assessment is performed.

## Results and limitations

The track contains 4,359 rows, 78 occupied-by-trajectory grid cells and 19 cells with repeated entries. Boundary jitter can increase this count. The three positive views formed one candidate at approximately (3.78, 7.85, 0.83) m. These coordinates represent visible surfaces in a nominal frame. They do not establish an asset ID, centre or independently verified location. Component labels are raw model hypotheses. Six offline tests passed. A JavaScript smoke test selected each of the four views with a mock DOM.

The 0.5 m grid tracks travel, not the camera field of view. A nearby second pump could merge under the association threshold. Future work should align new sessions, measure localization error with isolated evaluation data and compare loop frequency with and without memory under matched conditions.
The local Windows Qwen3-VL 4B replay returned visible=true and INSPECT for B and C with prior context. The same actions appeared in the original recordings. This verifies model input and output flow. It does not demonstrate improved navigation.
