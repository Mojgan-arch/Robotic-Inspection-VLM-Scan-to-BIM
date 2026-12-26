# Mission 01 | Simulated stair, ramp and P-01 survey

This is a supervised commissioning experiment with an explicit waypoint prior. It tests a prescribed route and collects candidate pump views. Exclude it from blind exploration or semantic recognition scores. No VLM runs. No controller reads the IFC or the Gazebo evaluation stream. The hall model supplies simulation and offline geometry checks. Use only a computer isolated from real robots.

## Execution

Run every shell from /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws. Stop conflicting simulations and command publishers. The launcher selects domain 71, localhost discovery and partition pump01_sim. Dependencies are the installed Go2 Jazzy workspace, Gazebo, ROS 2 Python, sensor_msgs_py, NumPy, YAML, TF2, the project scan mapping launch and CHAMP. No rebuild or system install is required. Run python3 -B src/scan_bim_bringup/mission01/test_mission.py first.

Use bash src/scan_bim_bringup/mission01/run.sh followed by one mode per terminal. Start stairs in T2, then mapping in T3, optional rviz in T4 and observe in T5. Once controllers and scan odometry are ready, start probe in T6. Inspect real simulated contacts and the independent height trace. Require six steps up, a stable crossing approximately 0.60 m above baseline and a controlled ramp descent to baseline. A finished sequence alone is insufficient. Stop the probe first and then T5, T4, T3 and T2. Only after a successful rehearsal repeat with full instead of stairs and mission instead of probe. A full run starts from the original nominal spawn. Pause Gazebo and interrupt T6 for an abnormal gait. The system has no physical emergency stop. Never run Nav2 or a second velocity source concurrently.

The script uses a new gait file in outputs/robotics/unitree_go2. The vendor gait is preserved. The 0.135 m swing is experimental, not adaptive foothold control. The original source reports 0.04 m. A higher swing does not establish feasibility. The 2D estimator may fail during elevation or pitching. The route assumes nominal initial alignment and may drift, particularly on long aisle traversals. Thresholds on IMU, scan, progress and cross-track deviation do not guarantee collision avoidance. There is no automatic bypass. Stop on any failed gate. Use the open roof for commissioning only.

## Evidence and limits

Six offline tests passed including ideal unicycle tracking. Neither Gazebo traversal nor capture has been demonstrated. The nominal horizontal centerline is 78.6 m. Offline continuous checks used a 0.65 m envelope with an extra 0.195 m minimum on the approach and 0.110 m beside the approach rail after excluding walking surfaces and their supports. This does not test foot clearance. The four planned views are a fan from one aisle, not a complete rear inspection.

Each run directory stores travel.csv and, for full runs reaching the survey, scan_A through scan_D NPZ files. Arrays include D455 image bytes with layout and encoding, camera K and distortion, depth, filtered D455 XYZ and Velodyne XYZ, frame names, timestamps and estimated transforms. Verify that P-01 is visible, the data are registered and the robot settled before using any frame. No fused BIM is claimed. Independent Gazebo poses are written under outputs/evaluation/mission01 only. Compare these offline. Clock samples are not synchronized to ROS. Future work includes contact-aware foot placement, tested 3D localization and additional views.

## Scan callback correction

The lab could not discover /go2_scan_odom. Python 3.12 signature inspection failed for the original deque callback. The wrapped callback passed an offline signature and delivery check. Restart mapping and verify live messages before motion. The lab cause remains provisional without its traceback.

### Lab publication recheck

The lab recheck received /go2_scan_odom at 1575.5 s of simulation time with parent scan_odom and child base_link. One message confirms publication only. Stability in motion and stair ascent remain unverified.

## First stair attempt

The operator reported stepping and stopping near the first riser. Visible height changes were 0.001 to 0.002 m. Ascent remains unverified. Terminal 6 closed and the stop reason is unknown. Do not restart the probe from a displaced pose.

## Stair stop diagnostics

Lab trace stairs_20261219_211825 ended in up after 8.412 s of logged simulation time. The operator reported closing the terminal. The final cause was not recorded. From the sourced, isolated lab workspace run python3 -B src/scan_bim_bringup/mission01/inspect_stop.py to sample current scan limits without publishing commands. New trials write events.log. Signal handling is best effort. A hard kill cannot guarantee a final log or a stop command.

### Post-stop lab evidence

The stationary post-stop lab check found no velocity publishers. All 20 current terrain checks passed. The last scan had 432 valid and 91 forward beams. This does not recover the cause of the earlier stop. Restart the stairs simulation before repeating the supervised probe.

## Flat-ground diagnostic after the interrupted stair trial

The lab probe in stairs_20261220_020238 stopped on Excessive tilt. Estimated remaining distance fell from 3.450 to 3.359 m. No ascent was demonstrated. The peak and cause are unknown. Compare stock swing (0.040 m) before further testing of the experimental 0.135 m swing. The starting position also changes, so this cannot isolate causality.

In the isolated lab simulation stop earlier launches. From /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws source ROS Jazzy and install/setup.bash in each shell. In src/scan_bim_bringup/mission01 use python3 -Bu flat_check.py start, then bash run.sh mapping and bash run.sh observe in separate shells. Once stable, use python3 -Bu flat_check.py test once. Requires the existing Go2 stack, NumPy, PyYAML and Linux procfs. Compare independent observer XYZ before and after against outputs/robotics/unitree_go2/flat_trial_<pid>.csv (time in seconds, planar displacement in metres, peak tilt in degrees and speed command in m/s). The console reports peak tilt on motion exit. Six offline mission tests and five synthetic roll checks passed. Lab baseline pending. Do not infer stair capability from flat travel.


## Extended approach and ascent attempt

The lab flat trial stopped on stale or missing odometry with 7.74 degrees peak inclination. The observer showed y about 16.953 m against nominal 17.100 m. Initial measured position was unavailable. No climb was verified.

Use a fresh flat_check.py start, mapping and independent observe as above. Instead of the short test, load ascent.rviz in RViz with simulation time in domain 71 on localhost. Run python3 -Bu ascent.py in this directory and press Enter after checking the green plan. Orange shows estimated travel. The new CSV uses the same exclusive per-launch slot with elapsed seconds, nominal x and y in metres, peak degrees and velocity commands in m/s and rad/s. A stale odometry sample triggers zero commands for up to five seconds awaiting recovery. Stop after ten seconds without 6 cm progress or 120 seconds total motion-loop time. Stock gait remains experimental for stairs. Verify height separately. Nine synthetic pose checks and two corridor rejection checks passed offline. ROS execution pending.


## Preview input correction

The lab run failed before the first plan publication because sys was missing. The corrected import allows the preview loop to read terminal input. With the same idle flat launch and mapping still running, rerun ascent.py. Confirm the green path before pressing Enter. Three mocked input cases passed offline. Live RViz confirmation remains pending.

## Stationary inspection at the stair approach

The lab reported 1.247 m last printed forward estimate, peak tilt 7.86 degrees and Approach blocked. Independent Gazebo readings settled near 0.242 m body height with about 0.003 m change. Ascent remains unverified. Run python3 -B step_profile.py in this directory with the stationary simulation and mapping active in local domain 71. The read-only script uses ROS Jazzy, sensor_msgs_py and NumPy to compare live scan decisions with Velodyne returns. A six-point synthetic filter test passed. Lab profiling is pending. Unsynchronized post-stop samples cannot reconstruct the triggering scan or certify traversability. Preserve the guard pending terrain classification.

## Stationary result and bounded approach retry

All 15 lab scans after stopping were clear (front minima 0.7569–0.7690 m). Fifteen clouds contained no near hits in the projection band. The central strip rose with distance, consistent with steps. These later samples cannot identify the original obstruction.

Repeat the extended approach from a fresh flat launch using ascent_hold.py instead of ascent.py, with the same Python and ROS dependencies. Keep mapping, observe and RViz active. Check the green path before Enter. On a forward block the script commands zero and saves the triggering LaserScan geometry under outputs/robotics/unitree_go2/blocked_<pid>_<ns>.json. It can resume automatically after five distinct clear checks. Persistent or repeated blocks abort. No gait change or stair classification is implemented. Two simulated recovery sequences, duplicate stamps, timeout, repeat limit, sparse scan and close obstacle guards passed offline alongside six mission tests. Live testing is pending.

## Persistent RViz path visibility

Load ascent.rviz with RViz in the lab as described above. Both paths use explicit XYZ offsets and the plan is 0.10 m wide. The operator reported visibility after setting Z to 0.30 m manually. Local YAML and archive checks passed. Reload in lab remains unverified. The latest hold trial ended with a repeated or persistent approach block near 1.40 m estimated travel and no sustained rise. Review blocked_<pid>_<ns>.json before retrying. A projected scan alone cannot identify the obstacle.

## Stationary tread evidence

The three lab block captures contained 9, 27 and 52 close forward beams at 214.4, 216.4 and 218.8 simulation seconds. The third event exceeded the retry budget. The scans lack height. To investigate while stationary, run python3 -B tread_check.py in this directory with domain 71 and local discovery in the sourced Jazzy workspace. Keep Gazebo and the robot TF publishers active. This read-only script uses sensor_msgs_py, tf2_ros, rclpy and NumPy. It prints independent body-frame bands and candidate rises for D455 and Velodyne. It reads no simulation truth. Latest transforms assume a stationary rigid mount. Sparse sampling, body pitch, occlusion and frame errors can mislead. A candidate does not authorize climbing. Synthetic stairs, flat ground, ramp, single obstacle, empty cloud and rotation with translation passed offline. Lab confirmation pending before gait work.

## Stationary capture for repeatable analysis

Lab tread_check returned one D455 band (x 0.60–0.85 m, z −0.041 m, 225278 finite input points) and no Velodyne bands (7040 points). Neither met the rise test. Keep the simulated robot stationary. Run python3 -B capture_treads.py beside tread_check.py in the same ROS environment. The script also requests Unitree lidar, saving available finite XYZ samples, source frames, stamps, latest transforms and body coordinates to a unique outputs/robotics/unitree_go2/treads_*.npz. Replay with python3 -B capture_treads.py FILE.npz using only NumPy and the local helper. A synthetic in-memory replay handled a single point and an empty array. Live capture is pending. Independent sensor times and occlusions limit comparisons. Inspect profiles before changing detection thresholds.


## Offline riser profile

Run python -B riser_profile.py PATH_TO_NPZ with NumPy from this directory. The offline detector complements tread_check where horizontal samples are missing. In treads_1797734581817197048.npz the D455 provided 225332 points. Five visible faces gave median forward separation 0.32050 m and upper-edge increment 0.09943 m. The camera timestamp preceded both lidars by 3 ms. In a separate check, Velodyne support counts within 25 mm forward and 15 mm beyond each visible height interval in the same strip were 0, 208, 87, 44, 18. Unitree counts were 0, 0, 40, 0, 25. These are associations only. No earlier edge, foot clearance, landing or ascent is verified. Flat and inclined synthetic clouds, empty input, one face and reversed rows returned no candidate. Check more viewpoints before control integration. The detector never reads evaluation truth.

## Experimental stair and ramp traversal in simulation

This trial tests access to elevated scan viewpoints. It does not collect pump evidence, call a VLM or certify climbing. Use only in the isolated lab Gazebo session with the existing Jazzy workspace, CHAMP checkout 3f25da71c59a37c96ab7631855962f76d02eff9c, colcon, CMake, Git, NumPy, PyYAML, ROS messages, TF2 and sensor_msgs_py. No new installation is intended. Keep the existing mission01 helpers and parent launch files. Extract new files directly here. Back up any locally edited documentation first.

From /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws in fresh terminals, prefix each mode below with bash src/scan_bim_bringup/mission01/terrain.sh. Stop previous mission, mapping and simulator processes before building. Terminal 2 runs build once, then start after Overlay ready. After activation run mapping in terminal 3, view in 4, observe in 5 and test in 6. Check the green path before pressing Enter. Orange is the scan estimate. Pause Gazebo and interrupt terminal 6 if unstable. Use a fresh simulation for each attempt. The original workspace remains available in a new terminal without sourcing the overlay.

The build copies champ_base into a unique outputs/robotics/unitree_go2/overlay_* directory. Only that copy is adapted. The simulation uses /m01/sim_velocity and /m01/terrain on localhost in domain 71. Each launch permits one terrain_<pid>.csv containing simulation ns, estimated planar pose in metres and radians, pitch, velocity commands, foot adjustments in metres and scan decision. Independent observer CSV files in outputs/evaluation/mission01 are for evaluation only. Check for an actual climb of approximately 0.6 m, supported travel across the landing and continuous descent back to floor height. A planar endpoint alone is insufficient.

~~~mermaid
flowchart LR
  A[Preview] --> B[Approach]
  B --> C[Three camera profiles]
  C --> D[Ascent]
  D --> E[Landing turn and traverse]
  E --> F[Ramp descent]
  C -->|Uncertain| G[Stop]
~~~

Eleven Python tests passed offline. The supplied snapshot yields a candidate 0.32050 m run and 0.09943 m rise. Neither C++ compilation nor live motion has been validated. The first edge may be extrapolated. A fixed six-step prior, nominal body height and foot locations, level approach, rigid laser placement and a commissioned ramp route are assumptions. The ramp uses fixed feedforward leg extension and no measured slope. No contact feedback, full body balance optimizer or guaranteed foot placement is provided. Inspect slip, controller limits, scan dropout and IMU tilt before extending the route.

## Synchronized retry for the simulated trial

The lab trial stopped before climbing with a combined geometry or timing error. The observed height change was about 0.001 m. The triggering pair was unavailable. The older stationary capture cannot identify the cause. Keep the existing compiled overlay. In terminal 6 run python3 -Bu src/scan_bim_bringup/mission01/stair_sync.py instead of terrain.sh test from the sourced workspace with domain 71, LOCALHOST discovery and pump01_sim partition. Start a fresh overlay simulation and mapping first. The existing per-launch CSV remains exclusive. This alternate entry point retains the route and controller, holds zero during delayed pairing and saves stop_<pid>_<scan_ns>.npz for a rejected pair in outputs/robotics/unitree_go2. Transfer that file for offline analysis. No control changes are inferred from a missing scan. Live validation is pending.


## First-edge anticipation trial

The 331 recorded commands in terrain_2392844.csv peaked at 15.58 mm additional front swing and zero rear increment. The final logged command passed the 3D check despite the 2D guard label. The later failed check is absent. This measures requested amplitude only. The alternate stair_sync.py trial advances the first front approach while preserving peak amplitude, rear logic and obstacle thresholds. Use the synchronized retry instructions above. All 16 Python tests passed. Actual foot motion and ascent remain unverified.


## Clock and pose checks

The lab run stopped during approach with the former combined clock or pose error. Its precise cause remains unknown. Replace stair_sync.py and use the fresh simulation procedure above. Repeated clock samples trigger zero commands and a bounded wait. Reversed time, a stalled clock and an odometry jump have separate diagnostics. All 18 offline Python tests passed, including repeated ticks followed by recovery, reversal, timeout and excessive displacement. Gazebo retry pending.


## Scan-time attitude replay

Offline replay of stop_2438802_117500000000.npz and 655 commands in terrain_2438802.csv reproduced six neighbors and four inconsistent points at (0.705, 0.112) m. Laser and cloud both stamped 117.500 s. Substitution of the final CSV pitch alone changed rejection to acceptance. This is a sensitivity test. Original IMU and odometry timestamps were absent. Peak requested front increment was 28.76 mm. The synchronized retry now buffers both streams and caches one pair per scan. Use the same isolated terminal 6 stair_sync.py procedure on a fresh launch. Twenty Python tests passed. Live validation and climbing remain pending.


## Run 2948137

The observer recorded a transient 6.42 cm rise, 28.23 cm lateral shift and 13.42 cm retreat over three intervals from closest approach. No sustained climb. The 847 commands peaked at 80.72 mm extra front lift and zero extra rear lift. Record foot contact and placement before changing speed.

## Go2 V2 experimental stair and ramp traversal

V2 is an isolated Gazebo experiment for gaining viewpoints in the pump hall. Its success criterion is a stable ascent, landing traverse and ramp descent verified independently. It is optional for the VLM and Scan-to-BIM work. No VLM inference, pump scan or IFC reconstruction runs here. Do not deploy this experimental controller to hardware.

### Setup and lab run

Keep the existing mission01 helpers, including stair_sync.py, terrain_overlay.py, flat_check.py, route.py, riser_profile.py, inspect_stop.py, tread_check.py, run.sh and ascent.rviz. Extract the V2 archive directly into mission01. Preserve local documentation changes before merging. Prior V1 launch scripts and installed packages remain separate. Use the existing pinned Go2 checkout, ROS 2 Jazzy, Gazebo Sim 8, xacro, ament, colcon, CMake, ros_gz_bridge, ros_gz_interfaces, tf2_ros, sensor_msgs_py, geometry_msgs, NumPy and PyYAML. Use the simulation only with domain 71, localhost discovery and partition pump01_sim, set by v2.sh.

Stop earlier project simulations, motion senders, SLAM and RViz. Use fresh terminals in /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws. Each command below runs in the indicated terminal. Allow startup to complete before proceeding.

| Terminal | Command | Condition |
|---|---|---|
| 2 | bash src/scan_bim_bringup/mission01/v2.sh build | Once per C++ change. Expect V2 overlay ready |
| 2 | bash src/scan_bim_bringup/mission01/v2.sh start | Wait for active controllers and stable feet |
| 3 | bash src/scan_bim_bringup/mission01/v2.sh mapping | Wait for repeated scan updates |
| 4 | bash src/scan_bim_bringup/mission01/v2.sh view | RViz plan and estimated track |
| 5 | bash src/scan_bim_bringup/mission01/v2.sh observe | Independent evaluation only |
| 6 | bash src/scan_bim_bringup/mission01/v2.sh check | Stationary verification only |
| 6 | bash src/scan_bim_bringup/mission01/v2.sh test | After successful check, inspect green route before Enter |

If preflight fails, do not issue motion. Inspect the error, four contact topics and foot transforms. On instability pause Gazebo and interrupt terminal 6. Use a fresh launch for another attempt. The original controller can be used again in a fresh terminal with the original launcher.

~~~mermaid
flowchart LR
  A[Scan odometry and D455] --> B[Route and stair model]
  B --> C[Per-foot targets]
  D[Contact sensors and foot TF] --> C
  E[IMU] --> C
  C --> F[CHAMP swing and stance]
  F --> G[Inverse kinematics and Gazebo]
  G --> D
  G --> E
  G --> H[Independent evaluation log]
~~~

The Python controller uses stage, heading error, tilt and support to regulate speed. Flat approach is now capped at 0.105 m/s, registered ascent at 0.085 m/s and descent at 0.08 m/s. It selects a first landing target inside each measured tread and applies a bounded support shift. CHAMP retains gait timing and inverse kinematics. A temporary Xacro wrapper preserves four fixed foot joints. The generated world adds the contact system if missing. The build copies only champ_base. See the [pinned Go2 source](https://github.com/Quad-Kinematics/unitree-go2-ros2-gazebo/tree/3f25da71c59a37c96ab7631855962f76d02eff9c), [Gazebo Contact system](https://github.com/gazebosim/gz-sim/blob/gz-sim8/src/systems/contact/Contact.cc) and [Jazzy ROS bridge](https://github.com/gazebosim/ros_gz/tree/jazzy/ros_gz_bridge).

Outputs under outputs/robotics/unitree_go2 include v2_build_* and v2_run_* stages, v2_<pid>.csv for published requests, v2_state_<pid>.jsonl for estimated pose, IMU, per-foot positions, contact flags and proposed corrections, and v2stop_* NPZ for rejected geometric associations. Observer files remain in outputs/evaluation/mission01. Never use observer coordinates for steering. Check the observer height trace, contacts and visual evidence together. The final planar goal cannot certify ascent.

Offline command from this directory is python -B -m unittest test_v2 test_sync test_mission test_terrain. All 33 Python tests passed, including 13 V2 tests. The overlay fixture uses synthetic source fragments and the sensor test uses XML fixtures. C++ compilation, Gazebo topic delivery, the new foot targets and physical traversal have not been verified. This is a heuristic gait controller. Contact means recent collision, including possible contact with a riser. No normal force, friction estimate, full dynamics solver or guaranteed touchdown is available. Body alignment, six steps, nominal ramp region and a reasonably accurate planar estimate remain assumptions. Validate on one controlled attempt and prioritize independent pump evidence work if locomotion remains unreliable.


## Flat approach isolation

The first lab V2 run passed the four-foot stationary check, then ended during line_up with Outside corridor. Reported final simulator y was about 18.412 m against a nominal 17.1 m start. The cause of retreat remains unverified. For the next controlled comparison Feedback.update caps forward requests at 0.105 m/s and zeros the five correction rows during line_up and unregistered ascent. Contact, attitude and corridor guards remain. Restart using the existing V2 build after replacing the Python module. All 34 Python tests passed. Gazebo comparison pending.

## Reverse motion audit for run 3141502

Run 3141502 ended in line_up with Outside corridor. All 154 logged forward requests were nonnegative (60 zero, peak 0.150 m/s). Estimated y increased 1.441 m. Independently, truth_20261220_180431.csv went from y=16.9035 to 18.4066 m across its full wall-clock recording. Do not align these endpoints by row or use truth for control. Proposed foot vertical corrections reached 26.6 mm in magnitude. Their causal contribution remains unknown. Compare a fresh Gazebo start with zero flat corrections and the reduced cap using v2.sh check then test after mapping starts. Keep the existing compiled overlay. Stop on retreat and inspect the actuator path before attempting stairs.

## Pump 01 flat bypass

The flat bypass prioritizes pump evidence after the V2 retreat. In an isolated Gazebo session use fresh terminals in /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws with the original Jazzy Go2 workspace and no V2 overlay. Extract beside drive.py. Run bash src/scan_bim_bringup/mission01/bypass.sh with one argument per terminal in order, start, mapping, view, optional observe, scan. Wait for steady odometry and the green plan before Enter in scan. Interrupt scan first on abnormal motion. Restart from spawn after a failure. The original installed gait is used with the existing SLAM transform adaptation. Dependencies include prepare_go2.py, run.sh, scan_mapping.launch.py, route.py, inspect_stop.py, ROS 2 Python, TF2, sensor_msgs_py and NumPy.

The prescribed route starts beside the stairs facing west. It omits the ramp. The RGB preflight precedes motion. Outputs in outputs/robotics/unitree_go2/bypass_TIMESTAMP include travel.csv, events.log, preflight and scan_A through scan_D PNG and NPZ pairs. NPZ retains camera bytes and layouts, finite D455 and Velodyne XYZ, timestamps and sensor transforms. D455 depth and calibration are included when advertised with the expected names and D455 color. Check rgb_topic before assuming registration. The lightweight pump01_views.zip excludes point clouds. Inspect visibility before VLM inference. Observer truth stays in outputs/evaluation/mission01.

All 37 offline tests passed including three bypass tests. No lab traversal or identification is claimed. Long-range scan drift, limited scan height, missing TF and camera topic differences can interrupt this supervised trial. No autonomous replanning or blind recognition score applies.

## Bypass lateral correction

The lab screenshot shows Cross-track error and approximately 8.76 m of scan displacement. The final observer position alone cannot distinguish drift from physical deviation. Long segments previously aimed only at the endpoint. The revision steers toward a moving point while retaining the 0.25 m stop. Use the same bypass.sh procedure from a fresh simulator and mapping start. Never re-anchor mid-route. Dependencies and capture outputs are unchanged. The exception includes the estimated pose and segment for further diagnosis. All 39 offline tests passed including ideal motion with an artificial 0.008 m/s lateral bias. Validate in Gazebo before using any views for VLM.

## Early west corner revision

The last printed west_return estimate had 0.342 m remaining before Approach blocked. The exact triggering distance was not logged in the supplied terminal excerpt. The prior turn was never reached. This revision moves the first endpoint 0.80 m earlier, requests a stationary southward turn and merges into the original aisle. A second stationary turn faces east. The 0.73 m forward guard remains active. All 40 offline tests passed. A 101-point sample of the merge against projected OBJ triangle boxes in the 0.01 to 0.65 m height band gave 0.85 m minimum nominal clearance. This excludes body sweep and odometry errors. Gazebo validation is pending.

Extract beside drive.py. Restart from spawn with fresh terminals in ros2_ws using bash src/scan_bim_bringup/mission01/bypass.sh and modes start, mapping, view, observe and scan in order. Never resume scan from the wall. Existing dependencies and evidence paths apply. Check travel.csv for turn_west_return and merge, then check all four images before inference.

## Tagged onboard inspection extension

See [the onboard guide](go2_inspection/README.md) for the five-terminal Gazebo run and package. The default bypass still uses four stations. The optional inspection mode uses the first three to avoid the historically interrupted leg to D. Launch only the separate onboard world and original controller. New dependencies include the local Qwen3-VL runtime for post-stop inference. The onboard ZIP preserves RGB, point clouds, motion logs and available model outputs. Six route and six onboard tests passed. The previous three untagged scans correctly produced no plate. Testing the new camera view in Gazebo remains necessary.


## VLM-guided navigation

The optional navigator in bypass.py reuses the tested planar driver with short image-selected goals. Follow [guided navigation](guided_nav/README.md) for the packaged ROS Jazzy and Ollama commands, required memory and onboard logs. The recorded start produced MOVE_FORWARD and scan_B produced CHECK with P-01. Closed-loop validation is pending.

## V2 sensor readiness

The dry run guided_20261222_142628 stopped before preflight. Run bash guided.sh dry with Gazebo playing and mapping active. The V2 callback waits up to 30 wall seconds for three advancing samples. WAIT reports simulation time, signed ages in milliseconds and odometry publisher count. Missing messages can reflect discovery, mapping or transport failures. Check mapping output if timestamps stall. No motion is requested while waiting. Twenty V2 tests and six driver tests passed locally. Verify on the lab simulator next.
