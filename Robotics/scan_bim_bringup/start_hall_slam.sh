#!/usr/bin/env bash
set -e
cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
export GZ_SIM_RESOURCE_PATH="$PWD/../industrial_environment/gazebo_world/hall_v07"
world="$GZ_SIM_RESOURCE_PATH/hall_v07_open.sdf"
test -f "$world"
dir="$PWD/src/scan_bim_bringup"
python3 -B "$dir/prepare_go2.py"
exec ros2 launch "$dir/go2_slam.launch.py" world:="$world" world_init_x:=2.0 world_init_y:=6.0 world_init_z:=0.375 world_init_heading:=0.0 rviz:=false gui:=true use_sim_time:=true
