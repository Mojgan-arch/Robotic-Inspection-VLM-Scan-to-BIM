# Visual navigation for simulated Go2

This experiment asks a local multimodal model to choose the next action from a stationary RGB image, laser options and the last six actions. It uses no waypoint list, previous pump boxes, IFC model, scan reconstruction or observer truth. The user goal is a visible pump assembly. No readable asset ID is assumed. The stock Go2 simulator supplies a known spawn. Live navigation has not yet been verified.

## Offline replay on Windows

Use the project Python environment, NumPy, the existing local Ollama runtime and qwen3-vl:4b under weights/pump_vlm. Leave port 11542 free. The local API helper is imported from src/scan_bim/pump_review/automated.py. Only its loopback client and host are used. From the repository root run

~~~powershell
Set-Location D:\Github_Multi-Robot-Scan-to-BIM-VLM
.venv\Scripts\python.exe -B ros2_ws/src/scan_bim_bringup/mission01/visual_nav/test_navigation.py
.venv\Scripts\python.exe -B ros2_ws/src/scan_bim_bringup/mission01/visual_nav/laptop.py
~~~

Inputs are outputs/vlm/navigation/preflight.png and outputs/vlm/mission01/scan_A.png through scan_C.png. Run 20261221_124709 used four separate requests without ranges, history or a demonstrated answer. The corridor yielded FORWARD and visible false. All three near views yielded INSPECT and visible true. The earlier three-view pilot provided an example response and was superseded. These are isolated replay decisions. They cannot establish autonomous arrival, recognition accuracy or closed-loop stability.

## Supervised lab procedure

Only use an isolated simulation with no real robot connected. Extract the visual_nav directory under ros2_ws/src/scan_bim_bringup/mission01 beside bypass.sh. Do not copy model weights to Ubuntu. Use the existing ROS 2 Jazzy workspace with Python, NumPy, Gazebo and the original Go2 controller. Verify an existing SSH service and laptop reachability first. Do not expose a public model endpoint. Keep host-key verification enabled.

In fresh Ubuntu terminals use /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws. Run bash src/scan_bim_bringup/mission01/bypass.sh start in T2 and the same command with mapping in T3. Wait for steady odometry. T4 view and T5 observe are optional. The previous green route is not used. Do not launch bypass.sh scan, Nav2, a second velocity source or a stale V2 overlay.

From the Windows repository root, replace LAB_HOST with the confirmed Ubuntu address.

~~~powershell
Set-Location D:\Github_Multi-Robot-Scan-to-BIM-VLM
.venv\Scripts\python.exe -B ros2_ws/src/scan_bim_bringup/mission01/visual_nav/laptop.py --lab LAB_HOST
~~~

This requests one stationary decision without creating a velocity publisher. Only after a successful dry check, add --gazebo to that laptop command to authorize motion in the isolated simulator. Pause Gazebo immediately for unexpected motion and interrupt the laptop controller. There is no physical emergency stop. Stay present. A disconnected SSH session may take time to close. The simulator checks fresh local data during each bounded move. The model never sends raw velocities.

Each session creates outputs/vlm/navigation/TIMESTAMP with a server log, numbered camera images and decision records. A CANDIDATE status means two successive INSPECT answers while stationary. It does not prove pump identity, range, or scan completeness. The 60-step limit, turn-cycle stop, lag and limited camera view can prevent success. The planar scan can miss height changes. Do not attempt stairs. Validate turns, drift and stopping behavior in the lab before extending range or adding viewpoint selection.

## Ubuntu local mode

For a single lab machine, local_nav.py replaces the SSH client. Keep lab.sh and all existing helpers beside it. Requirements are Python 3, NumPy, the existing isolated Gazebo and ROS 2 environment, and an authorized local Ollama server with qwen3-vl:4b on 127.0.0.1 port 11542. No installation or model download is performed here. The original SSH procedure is optional.

From ros2_ws run python3 -B -m unittest discover -s src/scan_bim_bringup/mission01/visual_nav without ROS or model inference. After model setup use python3 -B src/scan_bim_bringup/mission01/visual_nav/local_nav.py check. With the existing simulation and mapping active use dry for one stationary decision. Only use live after supervised validation in an isolated simulator. It requires explicit SIM confirmation. Frame PNGs and proposed decisions go to /media/tidop/Data/Robotic_VLM/logs/nav_TIMESTAMP. The shared disk may be readable by other users. Use approved simulation data only.

Ten offline tests passed on Windows including four simulated message exchanges. Ubuntu inference, disk execution permissions, timing and motion are pending. Next verify model availability and a stationary frame before authorizing any simulated motion.

## Transient synchronization recovery in Gazebo

The first live trial ended with Unsynchronized sensors. The original log did not identify a delayed topic. Keep lab.py and nav_sync.py together. From ros2_ws with the existing Jazzy simulation and local Ollama running, execute:

```bash
python3 -B -m unittest discover -s src/scan_bim_bringup/mission01/visual_nav
python3 -B src/scan_bim_bringup/mission01/visual_nav/local_nav.py dry
```

After a successful stationary decision, use live only in isolated Gazebo. A live timing hold sends zero velocity. Read SYNC HOLD ages in milliseconds on stderr. SYNC recovered means a subsequent snapshot passed timing checks. Persistent skew aborts. Four new mocked timing tests passed with the previous ten locally. Gazebo recovery remains unverified. Collect repeated age reports before attributing delays to a sensor.

## Live turn diagnostic trial

A lab RIGHT command ended in Odometry jump. The old message did not distinguish translation from yaw. The updated simulator controller limits turn onset and logs unusual deltas on stderr. It retains the skew hold and both displacement limits. Install the archive contents directly in visual_nav. With Gazebo and local Ollama running, use the dry procedure above, then from ros2_ws run:

```bash
python3 -B src/scan_bim_bringup/mission01/visual_nav/local_nav.py live
```

Confirm SIM only in the isolated simulator. Preserve ODOM, SYNC and traceback lines. All 18 local Python tests passed, including four motion tests. No live result is available for this revision. Compare repeated events against timestamp gaps before changing scan registration. IMU increments are diagnostic only.

## Laser interruption trial

The lab completed RIGHT and LEFT before a combined scan error during FORWARD. The triggering scan was not recorded. In the running isolated Gazebo environment with Jazzy and the workspace sourced, set ROS_DOMAIN_ID=71 and ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST. From ros2_ws run:

```bash
python3 -B src/scan_bim_bringup/mission01/visual_nav/laser_check.py
```

This subscriber requires rclpy, sensor_msgs and NumPy. It samples 20 scans within ten seconds. PASS requires increasing timestamps and successful scan guards. It does not certify forward clearance or reconstruct past scans. STOP requires inspecting valid counts, minimum range and bearing. In live mode the first forward laser fault cancels that primitive. A valid stationary snapshot permits a new decision without FORWARD until a turn finishes. Persistent faults abort. All 22 local unit tests passed. Gazebo recovery needs a lab trial. Save CANCEL FORWARD records to compare moving and stationary returns.

## Stationary recheck revision

This revision supersedes immediate cancellation for a narrow class of rear events. Four lab forward cancellations each had one close beam at +164 or -164.5 degrees and 0.5030 to 0.5127 m. The final LEFT exceeded estimated turn drift. The reflector and actual body displacement are unknown.

Install lab.py, nav_hold.py and test_hold.py alongside the preceding laser revision. From ros2_ws with Jazzy, NumPy, isolated Gazebo and local Ollama active, run unittest discovery and dry as above before supervised live. MOTION HOLD sends zero commands. FRESH x3 indicates valid new sample pairs, not permission by itself. Existing progress, jump, clearance and drift checks still apply. A failed recheck terminates. Record stderr and compare turn displacement with independent evaluation logs after the trial. All 27 local tests passed, including synthetic rear patterns. Simulator performance is unverified.

## Incomplete model replies

In the lab, LEFT took 9.2 s to infer. The next frame ended in Incomplete inference before a second action. The prior client discarded the finish reason. This revision requests a short schema-constrained answer with thinking enabled and logs reason and generated token count on truncation. No forward command is inferred from a failed response.

Copy policy.py and test_reply.py into the existing visual_nav module. With the existing Ollama model and isolated simulation running, execute from ros2_ws:

```bash
python3 -B -m unittest discover -s src/scan_bim_bringup/mission01/visual_nav
python3 -Bu src/scan_bim_bringup/mission01/visual_nav/local_nav.py dry
```

Check dry before live. VLM RETRY stationary indicates a single retry on the same image. All 33 local tests passed, including six mocked response cases. The new policy still needs live Ubuntu evaluation. Compare subsequent finish reasons and action quality. Schema compliance cannot establish visual correctness.

### Windows offline validation

An experimental short configuration ended with length at 256 and 512 tokens on preflight. It was discarded. With the shipped policy and all actions offered, local Qwen3-VL 4B returned stop on both first attempts. preflight.png yielded FORWARD (1479 generated tokens), and scan_A.png yielded INSPECT (238). Neither frame is the failing lab frame. The retry path was exercised with mocks. No ROS motion was requested.
