# Go2 inventory walkthrough

There is no custom robot controller in this stage. The README shell block invokes external tools. colcon discovered champ, champ_base, champ_msgs, unitree_go2_description and unitree_go2_sim as ament_cmake packages and unitree_go2_slam as ament_python. Discovery does not compile them. The initial suffix search returned unitree_go2_slam/launch/slam.launch.py only. Inspect launch directories before selecting a standalone entry point.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Missing set | External CLI invocation | README.md | rosdep check | 14 | rosdep |

The invocation consumes package manifests and reports missing dependencies. No upstream source line or launch signature is inferred from this output.

### Lab dependency recheck

The directory search on README line 13 located unitree_go2_sim/launch/unitree_go2_launch.py and unitree_go2_slam/launch/slam.launch.py. The former uses an underscore before launch. The rosdep check on line 14 passed. Plugin types and launch arguments still need inspection.

## Phase 2.3 lab build

The external ros_control.yaml selects joint_trajectory_controller/JointTrajectoryController under the instance name joint_group_effort_controller. Inputs are position and velocity states and the command interface is effort. Launch defaults include default.sdf and a spawn height of 0.375 m. The compiler trace identifies two sites for review, without establishing a runtime fault.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Foot contact publication | External | champ_base/src/quadruped_controller.cpp | QuadrupedController::publishFootContacts_ | 194 | CHAMP |
| Foot contact relay | External | champ_base/src/message_relay.cpp | MessageRelay::footContactCallback_ | 167 | CHAMP |

### Standalone launch observation

The default launch produced a visible model. The lab CLI rejected ros2 control before querying the manager. Discover controller_manager_msgs/srv/ListControllers with ros2 service find and submit an empty request. Match each returned name and state against ros_control.yaml. This read-only ROS service does not start controllers.

### Default-world controller check

The lab service response identifies the trajectory controller as active at a reported 250 Hz. The /cmd_vel type is geometry_msgs/msg/Twist. Check endpoint identities before publishing. A claimed effort command interface does not guarantee measured torque. Inspect the publisher of each joint sample before interpreting NaN values.

### Phase 2.4 short walk and planned hall spawn

The trial used a transient Python publisher on /cmd_vel with a 0.10 m/s request, 60 wall-clock iterations and a zero-command stop. No persistent script line numbers exist. Offline inspection found no triangle bounding boxes intersecting x=[1,4], y=[5,7], z=[0.001,1] m in the fixed OBJ archive. This only screens the initial spawn region. No reference geometry is passed to the navigation algorithm.

### Phase 2.5 hall spawn

The lab used the external launch entry point with the world argument pointing to hall_v07_open.sdf. Inspect go2 with gz model -m go2 --pose and compare XYZ and RPY across samples while simulation time advances. Query ListControllers again in the hall. The screenshot confirms model presence only.

### Phase 2.6 idle check

The lab loop queried gz model five times with two-second wall sleeps. No simulation timestamps were recorded. ListControllers returned active for joint_states_controller and joint_group_effort_controller. ros2 topic list showed /cmd_vel and /clock but did not identify subscribers or verify data rates.

### Phase 2.7 hall movement

The transient lab publisher reported a walk and STOP on the console. The follow-up gz model query returned XYZ (2.366680, 5.940750, 0.240589) m. The incomplete pasted script cannot establish the exact published sequence. The next read-only check uses ros2 topic echo with a single header from each cloud to identify the actual sensor frames.

### Phase 2.8 sensor headers and RViz

The lab used ros2 topic echo with --once --field header and best-effort reliability. Each call sampled a different instant. RViz transformed a visible cloud into base_link. Check each remaining frame separately before fusion.

### Phase 2.9 single-cloud checks

The transient lab callback inspect(msg, topic) read XYZ via sensor_msgs_py.point_cloud2.read_points_numpy, reshaped to N by 3 and selected rows with np.isfinite(xyz).all(axis=1). It printed counts and extrema in each source frame. No persistent script line ranges exist for this terminal snippet. tf2_echo resolved lidar_l1_link, velodyne, d455_camera_link, imu_link and camera_link.

### Phase 2.10 stationary overlap

check_overlap.py main() collects one latest message per topic, waits up to 20 seconds for TF, prints timestamps and compares pairs. It returns implicitly and closes ROS. voxels(points, transform, size) accepts N by 3 XYZ, a ROS Transform and metres per cell. It returns unique occupied indices. The line body = valid @ rotation.T + [t.x, t.y, t.z] transforms row vectors. The expression common = len(sets[i] & sets[j]) counts shared cells without weighting duplicate points.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Rigid transform and grid | Custom | check_overlap.py | voxels | 8–16 | NumPy |
| Latest samples and transforms | External calls | check_overlap.py | main | 19–54 | ROS 2 and TF2 |
| Stamp span and overlap | Custom | check_overlap.py | main | 54–62 | Python sets |

### Phase 2.11 lab overlap and Phase 2.12 paths

The lab executed a standalone copy. The source of record is src/scan_bim/robots/unitree_go2/check_overlap.py. The overlap_001.csv summary was transcribed from terminal output in TOPICS order. The script prints results and does not automatically write CSV.
