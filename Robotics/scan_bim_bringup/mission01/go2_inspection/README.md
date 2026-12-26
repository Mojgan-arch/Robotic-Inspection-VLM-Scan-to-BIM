# Onboard Go2 inspection in Gazebo

This is a new simulated episode. It uses the original bypass controller and a separate tagged hall with no fixed cameras. Waypoints determine travel. Qwen3-VL reads the plate and assesses visual coverage after Go2 stops. No IFC identifiers, evaluation logs or historical approvals enter inference. Physical operation is outside scope.

## Lab execution

Extract go2_inspection.zip under ~/Downloads. Keep the directory intact. The launch expects the existing built ROS Jazzy workspace under ~/projects/GitHub_Robotic_VLM/ros2_ws, the original CHAMP controller, Gazebo meshes, ros_gz bridge, NumPy, D455, TF, scan odometry and the existing Linux Ollama installation at /media/tidop/Data/Robotic_VLM. Do not source V2 or terrain overlays. Close earlier Gazebo and motion sessions. No workspace replacement or rebuild is required.

In each fresh terminal use cd ~/Downloads/go2_inspection and then run the corresponding command in order.

| Terminal | Command | Expected result |
|---|---|---|
| 1 | bash mission.sh model | Ollama on loopback port 11542. Reuse an existing matching server if available. |
| 2 | bash mission.sh start | Tagged world and stable simulated Go2 |
| 3 | bash mission.sh mapping | Scan registration |
| 4 | bash mission.sh view | RViz map and scan |
| 5 | bash mission.sh scan | Model check, D455 preflight and green plan |

Wait for the prompt and check the plan in RViz before Enter. Ctrl+C in terminal 5 requests a stop. The original controller checks ROS domain 71, partition pump01_sim, velocity endpoints, time, progress, tilt and obstacles. Keep these checks enabled. Stations A through C each save a color PNG and synchronized sensor NPZ. The fourth segment is excluded because the historical run stopped after C. The mission ends at C with no return path.

The terminal prints the full path of onboard.zip under outputs/robotics/unitree_go2/onboard_*. Wait for the process to finish before copying it. The archive is written before inference and refreshed afterward. On a stop it may contain partial observations. Check events.log and the terminal. Use bash mission.sh analyze /absolute/path/to/onboard_RUN to retry only inference on a complete folder. Preserve the folder name. The self-contained evidence package includes local image links, decision.json, travel.csv and the raw captures when available.

## Laptop reproduction and limits

From this source directory use the project interpreter with python -B -m unittest and python -B pack.py. The packaging input is outputs/vlm/active_perception/hall_v07_tagged.sdf. The generated world keeps the building and four tags. Six onboard tests and six bypass tests passed. A replay of three historical untagged D455 scans detected no plate in any view and refused a mocked COMPLETE decision. Only the lab can validate live motion, plate visibility, registration and model latency together.

Tag recognition requires two distinct separated views. The final visual disposition is specific to this simulated episode. Formal approval remains false. Low camera resolution, weak pedestal alignment, occlusion and scan drift can still require another inspection. Retain the original logs for diagnosis. Future work should test repeatability over independent starts.

## Offline audit of onboard_20261222_024105

Run from this directory using the project Python environment with NumPy and the sibling fusion, verification dependencies and portable reader on disk. No model server, simulator or evaluation truth is used.

```powershell
python -B audit_capture.py "$HOME/Downloads/Telegram Desktop/onboard_20261222_024105.zip"
```

Open outputs/vlm/onboard_review/<archive SHA-256>/index.html and audit.json. The reader accepts a flat ZIP or a single enclosing folder, compares nested copies when present, validates the RGB-D observations and replays the archived VLM response. The archived and replayed decisions both gave TAG_MATCH and REINSPECT despite a COMPLETE proposal. Only the base failed. Its original share was 27.18 percent. All six classes passed at 60 of 64 grid origins. The model's statement that every part was visible in every view should be treated cautiously. The shaft is especially difficult to see in A.

The existing capture supports a retrospective visual completion candidate under the sensitivity rule. The original controller and recorded disposition remain unchanged. Formal approval is outstanding. Before changing future acceptance criteria, validate a fixed grid convention on independent episodes. No further robot travel is needed for this audit.

## Robust fusion and paired mission validation

The current onboard default is phase64. The original controller, OCR criteria, 10 mm cell spacing and 30 percent threshold are unchanged. The method measures how the cell origin affects geometric acceptance. The VLM receives the same original geometry fields for comparability. The post-model gate uses the ensemble. The original replay mode is retained for old archives.

From this directory use the project Python interpreter with NumPy. Keep both original archives in Downloads/Telegram Desktop under the current user. This offline experiment does not contact Ollama or ROS.

```powershell
python -B validate_missions.py
python -B -m unittest
python -B -m unittest discover -s .. -p test_bypass.py
python -B pack.py
```

Open outputs/vlm/robust_validation/index.html and validation.json. The new deployment file is outputs/vlm/active_perception/go2_inspection_robust.zip. It contains the same go2_inspection directory name. Use a fresh parent directory to preserve previous installations.

| Capture | Model source | Legacy | Phase64 |
|---|---|---|---|
| onboard_20261222_024105 | Archived response and OCR | REINSPECT | COMPLETE |
| bypass_20261221_015443 | Deliberate mock COMPLETE with no tag | REINSPECT | REINSPECT |

All six geometric groups passed the ensemble in both captures. The tagged base passed 60 of 64 origins. The other five groups passed every origin. Twelve local tests and six route tests passed. COMPLETE describes visual coverage in an offline replay. It does not certify equipment condition, authorize hardware or replace formal review. The tagged example informed method development. The untagged example tests rejection only. Freeze this policy before collecting independent positive and negative runs.
