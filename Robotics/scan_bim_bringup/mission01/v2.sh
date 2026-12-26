#!/usr/bin/env bash
set -e
cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID=71 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST GZ_PARTITION=pump01_sim
dir="$PWD/src/scan_bim_bringup/mission01"
out="$PWD/../outputs/robotics/unitree_go2"
mkdir -p "$out"
case "$1" in
  build)
    python3 -B -c "from ros_gz_interfaces.msg import Contacts; assert hasattr(Contacts(), 'contacts')"
    (cd "$dir" && python3 -B -m unittest test_v2)
    stage=$(mktemp -d "$out/v2_build_XXXXXXXX")
    python3 -B "$dir/overlay_v2.py" "$PWD/src/unitree-go2-ros2-gazebo" "$stage"
    cd "$stage"
    export CMAKE_BUILD_PARALLEL_LEVEL=2
    args=()
    if colcon build --help | grep -q -- '--allow-overriding'; then args=(--allow-overriding champ_base); fi
    colcon build --base-paths src --packages-select champ_base "${args[@]}" --cmake-args -DCMAKE_BUILD_TYPE=Release
    test -f install/champ_base/lib/champ_base/quadruped_controller_node
    echo "$stage" > "$out/v2_overlay_path"
    echo "V2 overlay ready" ;;
  start)
    stage=$(cat "$out/v2_overlay_path")
    source "$stage/install/local_setup.bash"
    test "$(realpath "$(ros2 pkg prefix champ_base)")" = "$(realpath "$stage/install/champ_base")"
    exec python3 -B "$dir/overlay_v2.py" start ;;
  mapping|observe) exec bash "$dir/run.sh" "$1" ;;
  view) exec rviz2 -d "$dir/ascent.rviz" --ros-args -p use_sim_time:=true ;;
  check) exec python3 -Bu "$dir/walk_v2.py" check ;;
  test) exec python3 -Bu "$dir/walk_v2.py" ;;
  *) exit 2 ;;
esac
