## Compact decision recovery

The current packer emits guided_compact.zip. Earlier archive names below describe historical builds. In the extracted guided_compact directory with local Ollama running, use python3 -Bu retry_check.py /absolute/path/to/onboard.zip for guided_20261222_131527. This reads all three choice_14 images and contexts without ROS or motion. Live use requires a fresh isolated Gazebo launch. Substitute guided_compact for the old folder name.

All three recorded decisions ended with length. The cause of the excessive generation remains unknown. The first request constrains cue codes and retries request only an allowed action. A conflicting cue ends the cycle. Sixteen navigation and six driver tests passed locally. Verify actual model termination and choices before repeating the route.

# Stationary decision recovery

Run guided_20261222_125109 executed seven actions. The eighth frame shows mostly wall and floor. events.log ends with Incomplete decision. The original response metadata is unavailable, so token exhaustion remains unconfirmed.

Build from guided_nav with python -B pack_guided.py using the existing memory and tagged hall. Extract guided_recovery.zip under mission01. In guided_recovery use the five guided.sh commands below, replacing any earlier deployment path with guided_recovery. Model inference needs local Ollama. Two extra attempts use new images, regenerated options and shorter instructions. Rejected attempts write a PNG and JSON with completion reason and token counts when available. Exhaustion returns REINSPECT. Sensor and transport errors propagate. Fifteen navigation tests passed including synthetic incomplete replies. Validate actual model behavior at the corner in Gazebo next.

# Closed-loop autonomous inspection – Readme

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

## Closed-loop inspection

The lab trial guided_20261222_121838 stopped on Turn drift during a 63.59 degree LOOK_LEFT at step 10. The new controller offers looks up to 30 degrees and observes again between decisions. The driver still stops beyond 0.22 m of turn displacement. Scan drift and physical slip remain possible.

From the guided_nav source directory run python -B pack_guided.py. Extract outputs/vlm/guided_nav/guided_recovery.zip into mission01 and use guided_recovery as the working directory for the commands below. Keep the existing guided_nav installation separate. Start a fresh isolated scene at the nominal spawn. A dry decision and a live run use separate output folders.

Near the trail end, the model can request CHECK. A missing or unreadable plate or one matching read triggers a viewpoint change request when space remains. The next image includes the previous result in the decision context. Check the console for Inspection REINSPECT during collection. Final TAG_MATCH establishes two-view simulated tag agreement only. HUMAN_REVIEW flags conflicting or unexpected labels. REINSPECT can indicate exhausted views. A stop, timeout or guard exception is never a successful inspection.

Inspect choice files, check_*.npz, available plate crops, evidence.json when OCR ran, and status.json on normal return. A maximum of four checks, 48 decisions and eight consecutive stalled observations bounds the search. No evaluation poses are used. Thirteen unit tests passed. Offline extraction found candidate crops in archived A, B and C. Live route completion and complete component coverage remain unverified. Next repeat in Gazebo and compare actual viewpoint spacing and stop reasons.

## Execution

Use the existing Ubuntu ROS Jazzy workspace with stock CHAMP, Gazebo hall meshes, NumPy, D455, scan odometry and local Qwen3-VL 4B. Run these commands in separate terminals inside mission01/guided_recovery. Skip model if already running. Use isolated Gazebo only.

~~~bash
bash guided.sh model
bash guided.sh start
bash guided.sh mapping
bash guided.sh view
bash guided.sh dry
~~~

After DRY_NO_MOTION use bash guided.sh live in the last terminal and enter SIM. Stop with Ctrl+C. Outputs are under outputs/robotics/unitree_go2/guided_TIMESTAMP. The model receives local image choices and prior outcomes. The plate reader only sees the crop.
