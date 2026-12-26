#!/usr/bin/env bash
set -e
cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID=71 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST GZ_PARTITION=pump01_sim
dir=src/scan_bim_bringup/mission01/visual_nav
case "$1" in
  dry) exec python3 -Bu "$dir/lab.py" ;;
  live) exec python3 -Bu "$dir/lab.py" --gazebo ;;
  *) exit 2 ;;
esac

