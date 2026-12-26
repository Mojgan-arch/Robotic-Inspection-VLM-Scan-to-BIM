# Active perception and plate acquisition

The aim is to obtain a readable identifier without another locomotion trial. A separate hall copy adds four simulated black-on-yellow plates on the front pedestal faces. Eight static cameras provide paired views. The reader receives only a pixel crop and transcription instructions. Selection happens on the laptop after capture. This stage does not steer Go2 or prove that a new plate was present in the old episode.

## Laptop

Use the repository Python environment, NumPy, portable Ollama and qwen3-vl:4b. Keep weights/pump_vlm and the existing pump_review, verification, inspection_report and mission_decision modules. Run from the repository root in PowerShell.

```powershell
$stage = "src/scan_bim/active_perception"
.\.venv\Scripts\python.exe -B -m unittest discover -s $stage
.\.venv\Scripts\python.exe -B "$stage/benchmark.py"
.\.venv\Scripts\python.exe -B "$stage/package_lab.py"
```

Open outputs/vlm/active_perception/index.html alongside sample PNGs and synthetic.json. The generated calibration images share the plate glyphs. Five labeled examples matched exactly, including two P-01 projections. The blank produced UNKNOWN. Eight software tests passed. This small synthetic test does not measure rendered camera accuracy. Gazebo lighting, occlusion and image transport remain untested.

## Lab only

Extract plate_lab.zip once under ~/Downloads. Keep the plate_lab folder intact. Use two fresh Ubuntu terminals with ROS Jazzy, Gazebo, ros_gz_bridge, NumPy and the existing hall_v07 meshes at ~/projects/GitHub_Robotic_VLM/industrial_environment/gazebo_world/hall_v07. No project replacement or build is needed.

```bash
cd ~/Downloads/plate_lab
bash lab.sh world
```

Wait until rendering starts. In the second terminal run

```bash
cd ~/Downloads/plate_lab
bash lab.sh capture
```

Transfer the printed plate_views_*.npz intact. Stop the world with Ctrl+C. The experiment uses domain 72 and partition pump_plate_review. All eight images must arrive within 120 seconds. No robot, navigation stack or external service is required in the lab.

## Decision handoff

On the laptop run the following with the actual archive path.

```powershell
.\.venv\Scripts\python.exe -B "$stage/acquire.py" "PATH_TO_NPZ"
```

The archive hash names a folder containing eight original PNGs and candidate.json. A TAG_MATCH is provisional. Compare both views to the historical scene and require a documented independent link to the original assembly. If verified, copy an accepted full PNG into outputs/vlm/verification/evidence and record the readable_tag review under the verification README contract. Preserve all earlier reviews. A new simulator tag alone cannot authenticate historical identity. If continuity cannot be established, obtain a new complete inspection episode.

After review, run finalize.py with the candidate folder as its argument. It checks the proof digest and calls the existing policy. Six component approvals and an accepted identity are still required for COMPLETE. Synthetic tests never populate the ledger. Further work should validate capture across lighting changes and use a movable camera with calibrated pose feedback.

## Gazebo recording and all-view decision

The laptop run now accepts the eight RGB arrays in plate_views_1797901918708545159.npz. The fixed observer links contain camera sensors without visual meshes. Their physical housings are invisible in the scene. The rendered images are available in the report.

```powershell
$stage = "src/scan_bim/active_perception"
.\.venv\Scripts\python.exe -B "$stage/session_review.py" "$HOME/Downloads/Telegram Desktop/plate_views_1797901918708545159.npz"
```

This uses the existing local runtime plus the archived mission_decision inputs. No ROS process is required on the laptop. Inspect outputs/vlm/active_perception/618b696093a61c649ba0b12f4673c9672867d25707453b2f527222800e774115/index.html after successful execution. candidate.json records adaptive selection, all_views.json contains all eight reads and decision.json captures the separate mission inference. Keep the eight view PNGs with the HTML.

The first recorded Gazebo run yielded four agreeing pairs in order P-01, P-02, P-03 and P-04. All eight 1280 by 720 images had distinct pixel hashes. The eight local calls took 79.625 s in total including initial loading. These results supersede the earlier pending camera test for this scene. The original Go2 episode has no visible plate. This later recording is evidence for the tagged scene and cannot independently certify the older episode. Next test occlusion and document scene continuity before seeking sign-off.

The model proposed HUMAN_REVIEW and the policy retained it (136.18 s). All pair readings agreed. The remaining gap is historical association, not a disagreement between observed tag strings. Six component approvals remain pending.
