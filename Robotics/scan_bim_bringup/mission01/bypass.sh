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
  start)
    test -f "$world"
    mkdir -p ../outputs/robotics/unitree_go2
    python3 -B "$dir/prepare_go2.py"
    case "$(ros2 pkg prefix champ_base)" in *v2_build*|*overlay*) echo "Open a fresh terminal without overlays"; exit 1;; esac
    echo "$$ bypass" > ../outputs/robotics/unitree_go2/active_m01
    exec ros2 launch "$dir/go2_slam.launch.py" world:="$world" world_init_x:=19.85 world_init_y:=18.2 world_init_z:=0.375 world_init_heading:=3.141592654 rviz:=false gui:=true use_sim_time:=true ;;
  mapping|observe) exec bash "$dir/mission01/run.sh" "$1" ;;
  view) exec rviz2 -d "$dir/mission01/bypass.rviz" --ros-args -p use_sim_time:=true ;;
  scan) exec python3 -Bu "$dir/mission01/bypass.py" ;;
  *) exit 2 ;;
esac
