from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    hall = Path.cwd().parent / "industrial_environment/gazebo_world/hall_v07"
    world = hall / "hall_v07_open.sdf"
    if not world.is_file():
        raise FileNotFoundError(f"Launch from ros2_ws. Missing {world}")
    launch = Path(get_package_share_directory("unitree_go2_sim")) / "launch/unitree_go2_launch.py"
    args = dict(world=str(world), world_init_x="2.0", world_init_y="6.0",
                world_init_z="0.375", world_init_heading="0.0", rviz="false",
                gui="true", use_sim_time="true")
    return LaunchDescription([
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", str(hall)),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(launch)),
                                 launch_arguments=args.items())])
