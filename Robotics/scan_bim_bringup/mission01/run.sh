#!/usr/bin/env bash
set -e
cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID=71 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST GZ_PARTITION=pump01_sim
dir="$PWD/src/scan_bim_bringup"
export GZ_SIM_RESOURCE_PATH="$PWD/../industrial_environment/gazebo_world/hall_v07"
world="$GZ_SIM_RESOURCE_PATH/hall_v07_open.sdf"
case "$1" in
  stairs|full)
    test -f "$world"
    mkdir -p ../outputs/robotics/unitree_go2
    stage=$(mktemp -d "$PWD/../outputs/robotics/unitree_go2/gait_XXXXXXXX")
    python3 -B "$dir/mission01/prepare.py" "$stage"
    if [ "$1" = stairs ]; then x=19.85; y=16.3; yaw=-1.570796327
    else x=2.0; y=6.0; yaw=0.0; fi
    echo "$1" > "$stage/mode"
    echo "$$ $1" > ../outputs/robotics/unitree_go2/active_m01
    echo "RUN MODE: $1"
    exec ros2 launch "$stage/terrain.launch.py" world:="$world" world_init_x:="$x" world_init_y:="$y" world_init_z:=0.375 world_init_heading:="$yaw" rviz:=false gui:=true use_sim_time:=true ;;
  mapping) exec ros2 launch "$dir/scan_mapping.launch.py" ;;
  rviz) exec rviz2 -d "$dir/mapping.rviz" --ros-args -p use_sim_time:=true ;;
  observe) exec python3 -Bu "$dir/mission01/observe.py" ;;
  probe|mission) exec python3 -Bu "$dir/mission01/drive.py" "$1" ;;
  *) echo "Use stairs, full, mapping, rviz, probe or mission"; exit 2 ;;
esac
