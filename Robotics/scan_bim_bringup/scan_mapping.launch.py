from pathlib import Path
import tempfile
import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription, RegisterEventHandler, OpaqueFunction
from launch.event_handlers import OnShutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory("slam_toolbox"))
    config = yaml.safe_load((share / "config/mapper_params_online_async.yaml").read_text())
    params = config["slam_toolbox"]["ros__parameters"]
    params.update(base_frame="base_link", odom_frame="scan_odom", map_frame="map",
                  scan_topic="/scan", mode="mapping", resolution=0.05,
                  max_laser_range=20.0, map_update_interval=2.0, use_sim_time=True)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as out:
        yaml.safe_dump(config, out)
    def cleanup(context):
        Path(out.name).unlink(missing_ok=True)
    scan = Node(package="pointcloud_to_laserscan", executable="pointcloud_to_laserscan_node",
                remappings=[("cloud_in", "/velodyne_points/points"), ("scan", "/scan")],
                parameters=[dict(use_sim_time=True, min_height=-0.12, max_height=0.25,
                                 range_min=0.45, range_max=20.0, angle_increment=0.008727)])
    mapper = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(share / "launch/online_async_launch.py")),
        launch_arguments={"slam_params_file": out.name, "use_sim_time": "true"}.items())
    estimator = ExecuteProcess(cmd=["python3","-B",str(Path(__file__).with_name("scan_odom.py")),
                                    "--ros-args","-p","use_sim_time:=true"],output="screen")
    return LaunchDescription([estimator, RegisterEventHandler(OnShutdown(
        on_shutdown=[OpaqueFunction(function=cleanup)])), scan, mapper])
