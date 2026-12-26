## Compact decision recovery

The current packer emits guided_compact.zip. Earlier archive names below describe historical builds. In the extracted guided_compact directory with local Ollama running, use python3 -Bu retry_check.py /absolute/path/to/onboard.zip for guided_20261222_131527. This reads all three choice_14 images and contexts without ROS or motion. Live use requires a fresh isolated Gazebo launch. Substitute guided_compact for the old folder name.

All three recorded decisions ended with length. The cause of the excessive generation remains unknown. The first request constrains cue codes and retries request only an allowed action. A conflicting cue ends the cycle. Sixteen navigation and six driver tests passed locally. Verify actual model termination and choices before repeating the route.

# Guided navigation in the pump hall

Go2 searches the previously traversed aisle using an onboard D455 image at each stop. The remembered corridor limits exploration. The first landmark is a search hypothesis. No evaluation poses or fixed observer cameras enter the policy.

## Original navigation trial (historical commands)

From this source directory use the project Python environment with NumPy and run `python -B pack_guided.py`. This requires the spatial memory JSON and tagged hall SDF under outputs/vlm. Run `python -B -m unittest` and optionally `python -B replay.py` with the project Ollama runtime and onboard_20261222_024105.zip in ~/Downloads/Telegram Desktop. Replay uses a horizontal cloud slice and approximate sensor offset. It cannot measure closed-loop success.

Extract outputs/vlm/guided_nav/guided_nav.zip under mission01 on the lab computer. Run from the extracted guided_nav folder in five fresh terminals. Requires the existing Ubuntu ROS Jazzy workspace, stock CHAMP, Gazebo hall meshes, Python sensor bindings, NumPy and local Qwen3-VL 4B. Use isolated simulation only. Stop other controllers and restart the scene for each live trial.

1. `bash guided.sh model` if Ollama is down.
2. `bash guided.sh start` and wait for standing posture.
3. `bash guided.sh mapping` and wait for scan odometry.
4. `bash guided.sh view` for RViz.
5. `bash guided.sh dry` checks one decision without walking. After DRY_NO_MOTION review the choice. Run `bash guided.sh live` and confirm SIM to authorize movement. Ctrl+C interrupts. Green shows the selected translation only.

Inspect outputs/robotics/unitree_go2/guided_TIMESTAMP for choice images and JSON, travel.csv, events.log, normal status.json and onboard.zip. PUMP_01_CANDIDATE requires a separate P-01 crop reading. A single reading cannot certify inspection completion. Review events.log after errors.

Nine policy tests and six bypass tests passed locally. On recorded preflight and scan_B, Qwen chose MOVE_FORWARD and CHECK respectively. OCR returned P-01. Next measure live progress, drift, cancellations and false identification across repeated trials.

## Closed-loop inspection

The lab trial guided_20261222_121838 stopped on Turn drift during a 63.59 degree LOOK_LEFT at step 10. The new controller offers looks up to 30 degrees and observes again between decisions. The driver still stops beyond 0.22 m of turn displacement. Scan drift and physical slip remain possible.

Build with the same pack_guided.py command. Extract outputs/vlm/guided_nav/guided_closed.zip into mission01 and use guided_closed as the working directory for the five commands above. Keep the existing guided_nav installation separate. Start a fresh isolated scene at the nominal spawn. A dry decision and a live run use separate output folders.

Near the trail end, the model can request CHECK. A missing or unreadable plate or one matching read triggers a viewpoint change request when space remains. The next image includes the previous result in the decision context. Check the console for Inspection REINSPECT during collection. Final TAG_MATCH establishes two-view simulated tag agreement only. HUMAN_REVIEW flags conflicting or unexpected labels. REINSPECT can indicate exhausted views. A stop, timeout or guard exception is never a successful inspection.

Inspect choice files, check_*.npz, available plate crops, evidence.json when OCR ran, and status.json on normal return. A maximum of four checks, 48 decisions and eight consecutive stalled observations bounds the search. No evaluation poses are used. Thirteen unit tests passed. Offline extraction found candidate crops in archived A, B and C. Live route completion and complete component coverage remain unverified. Next repeat in Gazebo and compare actual viewpoint spacing and stop reasons.

## Separate stage documentation

The laboratory packer includes the [closed-loop inspection guide](../guided_closed/README.md) from its own stage directory. Earlier navigation notes remain here for reproducibility.

## Stationary recovery revision

The current packer produces guided_recovery.zip. See [decision recovery](../guided_recovery/README.md) for the attempt budget, deployment and validation. Previous package names refer to earlier runs.
