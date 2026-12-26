# Phase 2.2 — Go2 simulation preparation

Go2 will carry sensors for metric industrial reconstruction. Standalone simulation must establish stable motion before hall scans. This directory records integration evidence. The external checkout stays in the lab workspace.

## Laboratory inventory

Ubuntu 24.04.4 x86_64, ROS 2 Jazzy and Gazebo Sim 8.11.0. The supplied log identifies [Quad-Kinematics](https://github.com/Quad-Kinematics/unitree-go2-ros2-gazebo) at 3f25da71c59a37c96ab7631855962f76d02eff9c. Source occupied 39 MiB with about 11 GiB available. No submodule entries were printed.

```bash
cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon list
find src -type f -path '*/launch/*'
rosdep check --from-paths src --ignore-src --rosdistro jazzy
```

The check reported gz_ros2_control, joint_state_publisher_gui and realsense2_description missing. Inspect controller plugins separately. Sensor timing and walking remain unverified. Keep factory reference geometry out of robot inference.

### Lab dependency recheck

The second lab check reported all declared dependencies satisfied. ROS listed controller_manager, gz_ros2_control and robot_localization. The standalone launch candidate is unitree_go2_sim/launch/unitree_go2_launch.py. Inspect unitree_go2_sim/config/ros_control/ros_control.yaml for runtime plugins. Standalone launch was subsequently observed.

## Phase 2.3 lab build

All six packages built in 23.2 s. The lab reported 11 GiB free. Launch argument discovery succeeded. GCC flagged possible string operation overflows in champ_base. Verify the trajectory plugin before starting the default world.

```bash
cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 pkg prefix joint_trajectory_controller && ros2 launch unitree_go2_sim unitree_go2_launch.py rviz:=false gui:=true use_sim_time:=true
```

Balance remains unverified.

### Standalone launch observation

Lab screenshot confirms go2 in the default Gazebo world. The control CLI verb was unavailable. Check controller states directly with the ListControllers service. Sensor frame warnings remain under investigation. Balance and sensor messages are unverified.

### Default-world controller check

The default-world log reports 12 claimed effort commands. One joint sample contained finite positions and velocities but 12 NaN effort values. Mixed publisher durability and one lost message warrant checking /joint_states publishers. The model was nearly level in one pose. Sustained balance and torque feedback remain unverified.

### Phase 2.4 short walk and planned hall spawn

The operator saw several steps and a stop in the default world. Two reported poses differ by 0.13783 m horizontally. Continuous tracking and torque feedback remain unverified. For a lab spawn trial use hall_v07_open.sdf with world_init_x:=2.0 world_init_y:=6.0 world_init_z:=0.375 world_init_heading:=0.0. The subsequent hall launch is documented below.

### Phase 2.5 hall spawn

The laboratory screenshot shows building and go2 together in the entity tree and hall_v07_open.sdf as the building source. The robot is visible in the aisle. The follow-up below covers pose and controller state.

### Phase 2.6 idle check

Five idle hall poses showed at most 0.061 mm planar displacement from the first and a 0.630 mm height range. Both configured controllers reported active. The D455, RGB, two lidar, IMU and odometry topics were listed. See the subsequent header checks below.

### Phase 2.7 hall movement

The lab command printed STOP. The last idle pose and post-command pose differ by 0.2214 m horizontally. The final body was nearly level. The terminal paste is incomplete, so command duration, actual speed, sustained stopping and gait quality remain unverified. Next inspect live point cloud headers and RViz in the open hall.

### Phase 2.8 sensor headers and RViz

Sequential lab queries returned one header each for /unitree_lidar/points (lidar_l1_link), /velodyne_points/points (velodyne), /d455/points (d455_camera_link), /imu/data (imu_link) and /rgb_image (camera_link). RViz displayed a cloud with base_link fixed and global status OK. The display topic was collapsed. Sampling rates, calibration, synchronization and complete hall coverage remain unverified. Use the full roof world for research acquisition.

### Phase 2.9 single-cloud checks

All five frame lookups from base_link returned transforms after initial discovery warnings. One sample per cloud yielded finite XYZ counts of 214482/307200 (D455), 10763/18000 (L1) and 7040/7040 (Velodyne). Compare the same surfaces in base_link before fusion. The open roof and sensor fields of view can affect returns. Neither accuracy nor timing was measured.

### Phase 2.10 stationary overlap

RViz showed three enabled PointCloud2 displays and TF with base_link fixed and global status OK. Display topics were collapsed. To compare occupied cells with the robot stationary, place check_overlap.py in /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws, source Jazzy and install/setup.bash there and run python3 -B check_overlap.py. Requires rclpy, tf2_ros, sensor_msgs, sensor_msgs_py and NumPy. No recording or motion commands. A synthetic rotation, translation, duplicate and NaN test passed offline. The lab run is documented below. Sampling density, floor returns, visibility and grid boundaries affect overlap. Compare repeated synchronized scans before calibration decisions.

### Phase 2.11 lab overlap and Phase 2.12 paths

Lab sample overlap_001.csv in outputs/robotics/unitree_go2 contains reported cell counts and nanosecond stamps. At 10 cm the L1, Velodyne and D455 occupied 6811, 4479 and 6639 cells with pair intersections 1325, 738 and 619 in L1–Velodyne, L1–D455 and Velodyne–D455 order. At 20 cm the counts were 4524, 2710 and 2266 with intersections 1205, 523 and 470. The two lidar stamps matched and D455 was 30 ms later. This single stationary observation cannot validate calibration. Run from the project root after sourcing Jazzy and ros2_ws/install/setup.bash using python3 -B src/scan_bim/robots/unitree_go2/check_overlap.py.
