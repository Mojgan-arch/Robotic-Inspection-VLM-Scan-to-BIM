#!/usr/bin/env bash
set -e
cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 pkg prefix nav2_regulated_pure_pursuit_controller
"$(ros2 pkg prefix nav2_controller)/lib/nav2_controller/controller_server" --ros-args --params-file "$PWD/src/scan_bim_bringup/scan_nav.yaml" -r cmd_vel:=/go2_nav_raw &
pid=$!
trap 'kill -TERM "$pid" 2>/dev/null || true' EXIT
ros2 run nav2_lifecycle_manager lifecycle_manager --ros-args -r __node:=go2_nav_manager -p use_sim_time:=true -p autostart:=true -p "node_names:=[controller_server]"
