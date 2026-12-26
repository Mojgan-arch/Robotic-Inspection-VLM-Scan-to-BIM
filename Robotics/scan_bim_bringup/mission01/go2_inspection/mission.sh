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
case "$1" in
  model)
    cd /media/tidop/Data/Robotic_VLM
    export OLLAMA_MODELS="$PWD/models" TMPDIR="$PWD/cache" OLLAMA_TMPDIR="$PWD/cache"
    exec ./runtime/bin/ollama serve ;;
  start)
    test -f "$hall/meshes/part00.obj"
    case "$(ros2 pkg prefix champ_base)" in *v2_build*|*overlay*) echo "Use a fresh terminal without overlays"; exit 1;; esac
    python3 -B "$dir/prepare_go2.py"
    mkdir -p "$out"
    work=$(mktemp -d "$out/onboard_scene_XXXXXXXX")
    ln -s "$hall/meshes" "$work/meshes"
    cp "$here/onboard.sdf" "$work/"
    echo "$$ onboard" > "$out/active_m01"
    exec ros2 launch "$dir/go2_slam.launch.py" world:="$work/onboard.sdf" world_init_x:=19.85 world_init_y:=18.2 world_init_z:=0.375 world_init_heading:=3.141592654 rviz:=false gui:=true use_sim_time:=true ;;
  mapping) exec ros2 launch "$dir/scan_mapping.launch.py" ;;
  view) exec rviz2 -d "$here/bypass.rviz" --ros-args -p use_sim_time:=true ;;
  scan)
    cd "$here"
    python3 -B -c 'from reader import api,MODEL; assert "vision" in api("show",dict(model=MODEL))["capabilities"]; print("Model ready",MODEL)'
    cd "$HOME/projects/GitHub_Robotic_VLM/ros2_ws"
    exec python3 -Bu "$here/onboard.py" ;;
  analyze) exec python3 -Bu "$here/onboard.py" "$2" ;;
  *) exit 2 ;;
esac
