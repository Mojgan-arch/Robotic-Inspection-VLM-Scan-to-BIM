# Stationary local registration probe

This read-only Gazebo diagnostic compares five current Velodyne clouds with the archived A scan after a recovery corridor rejection. Keep the original simulation and mapping running and the robot stationary. Do not reset. Install local_relocalization beside inspection_resume under mission01 and run bash probe.sh there. Requires the original guided_20261223_170637/onboard.zip, ROS Jazzy, sensor_msgs_py, tf2_ros, NumPy and the existing workspace. No control publisher is created.

Transfer the printed probe_<time>.npz containing raw XYZ, lidar transforms, body odometry, timestamps, reference digest and coarse scores. The four displayed columns are candidate x and y translations in metres, original overlap and best overlap. Never apply them directly to control. A timeout requires checking ROS time and TF.

The archived self-check retained 6300 points and produced unit overlap. A synthetic shift of (+0.20, −0.10) m produced (−0.20, +0.10) m. Real scene accuracy remains untested. Next inspect individual timestamps, registration stability, rotation and geometric ambiguity before any motion.

## ROS Jazzy callback correction

The original lab run stopped during callback registration before any NPZ was written. Both single-message wrappers passed offline signature and queue tests. Rerun bash probe.sh in the same session and wait for Transfer. ROS delivery remains to be verified.

## Offline comparison of the interrupted mission

Run from the root with the project Python and NumPy.

~~~powershell
.venv/Scripts/python.exe -B ros2_ws/src/scan_bim_bringup/mission01/local_relocalization/compare.py "$HOME/Downloads/Telegram Desktop/probe_1798074849170999383.npz"
~~~

The script uses the retained A archive, V3 route, recovery module and measured camera mount. It writes probe_1798074849170999383_comparison.json under outputs/robotics/unitree_go2. Five time-matched scans yielded 45 local fits across three radii and three initializations. Raw waypoint distances were 0.4070–0.4079 m and adjusted distances 0.4167–0.4209 m. None satisfied the 0.40 m route gate. No motion was commanded. The route and scan alignment lack independent ground truth. Verify a separate recovery path before any motion.
