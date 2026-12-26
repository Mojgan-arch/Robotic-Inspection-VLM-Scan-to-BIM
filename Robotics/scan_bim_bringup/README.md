# Phase 3.1 planar mapping
The lab log for the manual launch showed building and go2 in pump_hall with both controllers active. The first lab map was received. The standalone hall launch wrapper remains unverified. This map supports navigation. Retain 3D clouds for reconstruction separately.

From /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws source /opt/ros/jazzy/setup.bash and install/setup.bash in each shell. Run colcon build --packages-select scan_bim_bringup and source install/setup.bash again. If the simulator is closed, run ros2 launch scan_bim_bringup hall.launch.py once. In another shell run ros2 launch scan_bim_bringup mapping.launch.py and check with python3 -B src/scan_bim_bringup/check_map.py. Stop mapping with Ctrl+C. The checker only observes live data. Resolve missing odometry TF before motion. No IFC input or velocity commands are used. The manifest has placeholder contact and license fields for local use pending owner details.

## First stationary map

Lab check_map.py received a 324 by 395 grid with 2228 known cells, 412 finite scan ranges and all three requested TF connections. RViz showed only Grid. Open the source file mapping.rviz from RViz File > Open Config for a top view. The preset passed offline YAML checks only. Dynamic tracking, map accuracy and coverage are pending.

## Phase 3.2 read-only frontier preview

The lab reported nav2_bringup installed, no active Nav2 planner in the supplied node list, 412 finite beams of 720 and 2228 known cells. The map_to_odom_tf_node name motivates checking for a static transform alongside SLAM. From the sourced lab workspace run python3 -B src/scan_bim_bringup/frontier_preview.py while stationary. Requires NumPy and tf2_msgs alongside the map checker dependencies. The ten-second snapshot reports observed TF channels, scan counts and an optional reachable candidate. No robot commands or action goals are sent. Multiple publishers on one channel cannot be distinguished. Offline checks passed for an open approach, blocked approach, boundary start and unknown map. Lab preview and actual navigation are pending.

### Lab TF inventory

The lab reported nav2_bringup 1.3.14 and /map_to_odom_tf_node advertising /tf_static. The actual frame pair still requires observation. Keep navigation inactive if both channels carry map to odom.

## Phase 3.2 TF correction

Lab: map to odom appeared on both TF channels. Of 720 beams 411 were valid and zero below 1 m. The 1125 frontier cells produced no reachable centers. Stop the old simulator, SLAM and RViz before restarting with bash src/scan_bim_bringup/start_hall_slam.sh from ros2_ws on the lab host. Launch mapping separately and run python3 -B src/scan_bim_bringup/frontier_check.py. The new launcher supersedes hall.launch.py for mapping. No motion is commanded. Synthetic selection, blocked start and launch structure tests passed offline. Lab verification is pending.

### Stationary start rejection

Lab screenshot: Move Camera was added in RViz. The local preset now requests this tool on startup. The start window had 359 free and two unknown cells, no positive or outside cells. Four clear centers existed globally but none were reachable. The robot remained stationary. Run python3 -B src/scan_bim_bringup/frontier_check.py from the sourced lab workspace to inspect unknown offsets with the updated script.

## Phase 3.3 simulated frontier navigation

Gazebo only. Never connect this trial to hardware. The lab reported dynamic map-to-odom alone, 412 valid returns, and two unknown start offsets (1,8) and (1,9). No autonomous run has been verified. This trial uses only live SLAM, TF, odometry and projected scans. It does not use IFC targets, VLM or Gazebo poses.

Run from /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws after sourcing Jazzy and install/setup.bash. Keep corrected Gazebo and SLAM running. Start bash src/scan_bim_bringup/explore_nav.sh separately. Run python3 -B src/scan_bim_bringup/explore_go2.py for preview. Append --run-sim only for an isolated simulator. Interrupt the explorer first with Ctrl+C. Pause Gazebo in an emergency. No build is needed for these source entry points. Dependencies include NumPy, rclpy, tf2_ros, Nav2 controller, lifecycle manager and regulated pure pursuit.

The process limits a run to 60 goals or roughly 15 minutes. A stop does not certify coverage. A final grid is exported to outputs/slam/run_*/ as NPZ, PGM and YAML on normal exit or handled interruption with map data. Six offline tests passed via python -B test_explore_grid.py. No map is supplied to the robot as prior truth. The local free-space inference extrapolates along rays through the lidar blind region. It can miss low, tall or occluded obstacles. The assumed square is not a measured robot footprint. Inspect stairs, ramps and blind areas separately. Validate path following, TF latency, stopping and coverage in simulation before expanding the trial.

## First FollowPath failure and bounded diagnostic

The first hall FollowPath goal aborted after about 20 seconds with Failed to make progress. The operator saw stepping in place. The controller became active after an initial TF wait. No command history was recorded. Do not retry the full loop yet. With the simulator isolated and the existing stack active, run python3 -B src/scan_bim_bringup/trial_go2.py --one-goal-sim from ros2_ws. It attempts one path for up to 12 wall seconds after acceptance. Compare raw and sent Twist samples with odometry and independent Gazebo poses. Ctrl+C requests cancellation. Offline syntax and six grid tests passed. This diagnostic has not run in ROS yet.

## Phase 3.3.2 scan odometry trial

The 12 s lab trial issued forward Twist requests around 0.04–0.067 m/s. Reported odom-to-base translation stayed at 0.000 m while yaw changed. Gazebo endpoints differed by 0.34153 m. The acquisition windows differ. No EKF cause has been established. Keep ground truth out of control.

This optional branch estimates a correction above the original odom frame. Use only in isolated Gazebo. Keep the corrected hall running. Stop the old explorer, controller, RViz and mapping. In separate Jazzy shells at /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws source install/setup.bash after /opt/ros/jazzy/setup.bash. Launch ros2 launch "$PWD/src/scan_bim_bringup/scan_mapping.launch.py", then bash src/scan_bim_bringup/scan_nav.sh. Restart RViz. Run python3 -B src/scan_bim_bringup/scan_trial.py for preview. Only in simulation with stable estimates append --one-goal-sim. Stop the trial first. Never run the original explorer against this frame tree. Revert by stopping these processes and restarting the previous stack. This profile starts a fresh map.

NumPy, ROS TF2 and existing Nav2 dependencies suffice. Five synthetic registration tests passed including an unobservable wall. Gazebo tracking remains unverified. Sparse scans, tilt, repeated geometry and changing returns may bias registration. No covariance model is provided. Scan odometry and SLAM share correlated observations. Stop for drift or rejected updates. This is a diagnostic fallback, not a validated localization system.

## Scan callback correction

The lab could not discover /go2_scan_odom. Python 3.12 signature inspection failed for the original deque callback. The wrapped callback passed an offline signature and delivery check. Restart mapping and verify live messages before motion. The lab cause remains provisional without its traceback.

### Lab publication recheck

The lab recheck received /go2_scan_odom at 1575.5 s of simulation time with parent scan_odom and child base_link. One message confirms publication only. Stability in motion and stair ascent remain unverified.
