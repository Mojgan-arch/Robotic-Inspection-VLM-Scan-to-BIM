#!/usr/bin/env bash
set -eo pipefail
source /opt/ros/jazzy/setup.bash
export GZ_PARTITION=pump_plate_review ROS_DOMAIN_ID=72 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
dir="$(cd "$(dirname "$0")" && pwd)"
hall="$HOME/projects/GitHub_Robotic_VLM/industrial_environment/gazebo_world/hall_v07"
case "$1" in
  world)
    test -f "$hall/meshes/part00.obj"
    export GZ_SIM_RESOURCE_PATH="$hall"
    work=$(mktemp -d)
    ln -s "$hall/meshes" "$work/meshes"
    cp "$dir/hall_v07_tagged.sdf" "$work/scene.sdf"
    exec gz sim -r "$work/scene.sdf" ;;
  capture)
    args=()
    for i in {0..7}; do args+=("/inspection/view$i@sensor_msgs/msg/Image[gz.msgs.Image"); done
    "$(ros2 pkg prefix ros_gz_bridge)/lib/ros_gz_bridge/parameter_bridge" "${args[@]}" &
    bridge=$!
    trap 'kill "$bridge" 2>/dev/null || true' EXIT
    python3 -Bu "$dir/capture.py" ;;
  *) exit 2 ;;
esac

