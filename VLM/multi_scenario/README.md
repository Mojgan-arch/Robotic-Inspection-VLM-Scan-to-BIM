# Multi-scenario visual identification

This stage measures plate transcription and the effect of pairing two observations. It runs locally without a ROS graph, motion commands or any new camera session. The model sees only image bytes and a fixed transcription prompt. The scorer alone uses the expected labels from the simulated fixture layout.

## Reproduce from the project root

Use the project Python environment, NumPy, the existing Windows Ollama runtime and qwen3-vl:4b. The helper uses loopback port 11542 and the configured model directory under weights/pump_vlm. Place the original plate_views_1797901918708545159.npz and the wall-run onboard.zip containing choice_07.png in ~/Downloads/Telegram Desktop. Check that the wall image matches the recording before scoring.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/multi_scenario/collect.py
.venv/Scripts/python.exe -B src/scan_bim/multi_scenario/score.py
.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/multi_scenario
~~~

Open outputs/vlm/multi_scenario/index.html. Each PNG has a JSON response with input digest and model details. results.json contains raw strings, accepted IDs, decisions and timings. cases.csv gives one row per decision check. The collector reuses matching input and model records. Archive the output directory before a fresh run or a prompt change. The original source captures and prior results are unchanged.

## Scope

Eight fixed Gazebo views yield cropped yellow plates. For the first camera of each pair we also take the left half or sample every fourth pixel along each axis. These variants test the reader after localization. One recorded Go2 wall frame is a negative control. The wall is reused in four policy checks. Mixed pairs are constructed from actual predictions. Missing and duplicate cases check evidence handling.

TAG_MATCH is an identity outcome only. This experiment cannot assess walking, complete pump detection in arbitrary scenes, component visibility or functional state. Target permutations and altered inputs are correlated. Independent scenes, lighting variation and naturally obstructed onboard plates are future validation inputs. No evaluation poses are used.

## Measured laptop run

Qwen3-VL 4B (digest prefix a1b29c246319) produced 16 completed responses across 17 calls. The eight original crops and four reduced inputs all matched their simulated labels. The wall returned UNKNOWN. Three partial inputs produced P- fragments rejected by the parser, and partial_2 ended with an incomplete transcription. No partial input yielded an explicit UNKNOWN. The median duration for 16 returned responses was 3.353 s including the initial 65.260 s response. The failed response has no recorded duration.

All 40 decision checks returned the specified outcomes. Four target pairs matched and 12 other-asset queries were rejected. Four cases each covered partial, reduced, wall, conflicting, duplicated and missing views. The incomplete response correctly triggered REINSPECT. No false match occurred. Four unit tests passed. These checks do not establish population accuracy. A priority for future work is to distinguish explicit abstention, malformed predictions and model timeouts under natural occlusion.
