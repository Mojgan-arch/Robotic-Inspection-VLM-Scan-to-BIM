# Launch and verification
Both generate_launch_description() functions return ROS launch descriptions without arguments. hall.launch.py resolves the world from the workspace and delegates spawning to unitree_go2_sim. mapping.launch.py copies installed SLAM Toolbox parameters to a temporary file and sets scan_topic="/scan". cleanup(context) removes this copy on shutdown. External pointcloud_to_laserscan and SLAM Toolbox handle projection and mapping. check_map.py main() waits up to 25 seconds and prints latest TF availability, finite beams and len(grid.data)-grid.data.count(-1). It returns implicitly. CMake installs launch files. package.xml lists runtime dependencies.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Spawn pose | Custom arguments | launch/hall.launch.py | generate_launch_description | 8�20 | ROS launch |
| Projection and occupancy grid | External engines with custom parameters | launch/mapping.launch.py | generate_launch_description | 12�31 | pointcloud_to_laserscan and SLAM Toolbox |
| Transform connectivity and cell count | Custom check | check_map.py | main | 11�35 | tf2_ros and rclpy |

## First stationary map

check_map.py main reported three positive TF checks and a live occupancy grid. mapping.rviz lines 7�14 configure the map display and lines 15�23 configure laser returns. RViz handles rendering. The source preset requires no rebuild. No SLAM parameters changed.

## Phase 3.2 read-only frontier preview

frontier_preview.py window(mask, radius) returns local counts using summed areas. preview(grid, start, resolution) takes a row-column start and returns frontier count, reachable count and an optional score, row, column and path length. The expression clear = window(free, r) == (2*r + 1)**2 excludes unknown and out-of-grid space. main() samples the live graph, requires an axis-aligned map, and prints the candidate center. It uses no reference IFC or Gazebo truth.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Window sums | Custom | frontier_preview.py | window | 8–12 | NumPy |
| Reachability and ranking | Custom | frontier_preview.py | preview | 15–40 | deque and NumPy |
| Coordinate conversion | Custom with external TF | frontier_preview.py | main | 43–101 | rclpy and tf2_ros |

### Lab TF inventory

In frontier_preview.py, track filters each TFMessage by parent map and child odom. The lab node inventory alone does not identify those fields. Inspect the installed launch file for the static broadcaster before changing any launch settings.

## Phase 3.2 TF correction

prepare_go2.py adapt(source) checks the installed Python AST, removes the single list entry from the generated text and preserves the original. The node declaration remains unused. The Bash wrapper selects this local file without rebuilding. frontier_check.py mirrors the preview with a start-window histogram and suppresses candidates on unexpected channels. No movement is authorized by its output.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Transform ownership | Custom validation | prepare_go2.py | adapt | 6–29 | Python ast |
| Reachability | Custom | frontier_check.py | preview | 15–40 | NumPy |
| Start-window counts | Custom | frontier_check.py | main | 43–112 | rclpy and NumPy |

### Stationary start rejection

frontier_check.py main now prints np.argwhere(patch == -1) - r to express unknown cells relative to the start. Two synthetic unknown corners reproduced zero reachable centers. The RViz Tools list includes MoveCamera. The updated preset has only passed YAML parsing locally.

## Phase 3.3 simulated frontier navigation

explore_grid.py observed(shape, sensor, angles, ranges, resolution, grid=None) returns a ray mask. plan(grid, start, s, evidence, visits, yaw) returns a path, reachable count and inferred gap count. The expression free | gaps constructs temporary support. window is imported from frontier_check.py. test_explore_grid.py exercises holes, occlusion, blocked paths, costs, unknown space and endpoint margins.

explore_nav.sh starts an isolated command output and lifecycle manager using explore.yaml. Nav2 handles path tracking and local collision checks. explore_go2.py main() subscribes, checks freshness, creates FollowPath goals and forwards bounded Twist messages only in run mode. ready() raises on missing inputs or unexpected endpoints. The check is not hardware isolation. spin(seconds) services callbacks. transform(frame) queries latest TF. cell(x,y) converts metres to fractional row and column. save(m) writes the final occupancy grid. External Nav2 success is not a coverage certificate.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Ray sampling | Custom | explore_grid.py | observed | 8–24 | NumPy |
| Frontier ranking and BFS | Custom | explore_grid.py | plan | 27–59 | NumPy, deque |
| Heading | Custom | explore_go2.py | yaw | 24–25 | math |
| Raster export | Custom | explore_go2.py | save | 28–40 | NumPy |
| Data validity | Custom | explore_go2.py | ready | 77–96 | ROS 2 |
| Path execution | Custom orchestration | explore_go2.py | main | 43–183 | Nav2 FollowPath |

## First FollowPath failure and bounded diagnostic

trial_go2.py is a separate one-goal variant. It selects the configured progress checker when supported, aligns pose headings with the path, samples the last controller request and outgoing command every half second and measures odom TF displacement. The sending log is not proof of receipt. The original loop remains unchanged.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Heading and quaternion | Custom | trial_go2.py | main | 129–150 | math |
| Odometry delta and command comparison | Custom | trial_go2.py | main / odom_pose | 163–187 | tf2_ros, math |

## Phase 3.3.2 scan odometry trial

scan_mapping.launch.py starts scan_odom.py, the scan converter and SLAM with scan_odom as its odometry frame. The chain is map to scan_odom to odom to the existing robot frames. scan_nav.sh uses scan_nav.yaml for the separate local costmap frame and velocity topic. scan_trial.py replaces only the trial entry point. The original loop remains isolated. metrics() compares latest topic positions, which may have unequal timestamps or lack integrated pose. Inspect raw velocity separately before attributing the fault.

scan_odom.py project(ranges, angle, step, pose) returns finite planar points. match(ref, cur, initial) returns a correction or None. Its custom association uses idx = dist.argmin(axis=1). NumPy solves the linearized system. main() queries TF at the scan stamp, updates keyframes and publishes planar odometry. test_scan_odom.py covers rest, motion, noise, a wall and insufficient data.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Rotation and projection | Custom | scan_odom.py | rot, yaw, project | 6–19 | NumPy |
| Point-to-line fit | Custom matching and external linear solver | scan_odom.py | match | 22–57 | NumPy |
| Correction composition | Custom | scan_odom.py | main | 60–141 | TF2 and rclpy |
| Frame selection | Custom configuration | scan_mapping.launch.py | generate_launch_description | 12–33 | SLAM Toolbox |
| Trial comparison | Custom | scan_trial.py | main, metrics | 43–224 | Nav2 and TF2 |

## Scan callback correction

In scan_odom.py main, line 76 now uses lambda msg: latest.append(msg). Jazzy can inspect the one-argument Python callable before passing LaserScan samples. The offline check bound one argument and verified queue insertion.

### Lab publication recheck

The lab received a nav_msgs/Odometry sample after the callback change. The covariance arrays are unpopulated defaults. Use the independent mission01/observe.py height trace for offline assessment of vertical motion.
