#!/usr/bin/env bash
set -eo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$HOME/projects/GitHub_Robotic_VLM/ros2_ws"
source /opt/ros/jazzy/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID=71 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST GZ_PARTITION=pump01_sim
dir="$PWD/src/scan_bim_bringup"
hall="$PWD/../industrial_environment/gazebo_world/hall_v07"
export GZ_SIM_RESOURCE_PATH="$hall"
out="$PWD/../outputs/robotics/unitree_go2"
export OLLAMA_HOST=127.0.0.1:11542 OLLAMA_NO_CLOUD=1
case "${1:-}" in
  dry|live) exec python3 -Bu "$here/run_entry.py" "$1" ;;
  *) echo "Use dry or live"; exit 2 ;;
esac
