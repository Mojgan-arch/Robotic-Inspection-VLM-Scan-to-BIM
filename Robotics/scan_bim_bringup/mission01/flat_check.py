"""Gazebo-only CHAMP flat acceptance trial. No stair or full route commands."""
import math
import os
from pathlib import Path
import signal
import sys
import time
import numpy as np
from inspect_stop import distances, reason

ROOT = Path("/home/tidop/projects/GitHub_Robotic_VLM")
OUT = ROOT / "outputs/robotics/unitree_go2"


def launch():
    import tempfile
    import yaml
    from ament_index_python.packages import get_package_share_directory
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from prepare_go2 import adapt
    pkg = Path(get_package_share_directory("unitree_go2_sim"))
    gait = yaml.safe_load((pkg/"config/gait/gait.yaml").read_text())
    if not math.isclose(gait["/**"]["ros__parameters"]["gait"]["swing_height"], .04):
        raise SystemExit("Expected original 0.04 m swing")
    OUT.mkdir(parents=True,exist_ok=True)
    file = Path(tempfile.mkdtemp(dir=OUT,prefix="flat_"))/"baseline.launch.py"
    file.write_text(adapt((pkg/"launch/unitree_go2_launch.py").read_text()))
    hall = ROOT/"industrial_environment/gazebo_world/hall_v07"
    os.environ["GZ_SIM_RESOURCE_PATH"] = str(hall)
    (OUT/"active_m01").write_text(f"{os.getpid()} flat")
    os.execvp("ros2",["ros2","launch",str(file),"world:="+str(hall/"hall_v07_open.sdf"),
        "world_init_x:=19.85","world_init_y:=17.1","world_init_z:=0.375",
        "world_init_heading:=-1.570796327","rviz:=false","gui:=true","use_sim_time:=true"])


def tilt_of(q):
    norm = q.x*q.x+q.y*q.y+q.z*q.z+q.w*q.w
    if not .95 < norm < 1.05:
        raise ValueError("Invalid quaternion")
    return math.acos(max(-1., min(1.,1-2*(q.x*q.x+q.y*q.y)/norm)))


def run():
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data as qos
    from rclpy.time import Time
    from sensor_msgs.msg import Imu, LaserScan
    from nav_msgs.msg import Odometry
    from geometry_msgs.msg import Twist
    pid, mode = (OUT/"active_m01").read_text().split()
    if mode!="flat" or b"baseline.launch.py" not in Path("/proc",pid,"cmdline").read_bytes():
        raise SystemExit("Restart using flat_check.py start")
    rclpy.init(args=[])
    n = rclpy.create_node("flat_check",parameter_overrides=[Parameter("use_sim_time",value=True)])
    data = {}
    peak = 0.
    def imu(m):
        nonlocal peak
        peak = max(peak,tilt_of(m.orientation))
        data["imu"] = m
    n.create_subscription(Imu,"/imu/data",imu,qos)
    n.create_subscription(LaserScan,"/scan",lambda m:data.update(scan=m),qos)
    n.create_subscription(Odometry,"/go2_scan_odom",lambda m:data.update(odom=m),qos)
    def spin(dt):
        end = time.monotonic()+dt
        while time.monotonic()<end:
            rclpy.spin_once(n,timeout_sec=.01)
    def check():
        t = n.get_clock().now().nanoseconds
        for key in ("scan","imu","odom"):
            if key not in data or not t or abs(t-Time.from_msg(data[key].header.stamp).nanoseconds)>600000000:
                raise RuntimeError("Missing or stale "+key)
        if peak>.48:
            raise RuntimeError(f"Tilt exceeded: {math.degrees(peak):.2f} deg")
        block = reason(distances(data["scan"]),False,True)
        if block:
            raise RuntimeError(block)
        names = sorted(e.node_name for e in n.get_subscriptions_info_by_topic("/cmd_vel"))
        if names!=["gazebo_bridge","quadruped_controller_node"] or n.count_publishers("/cmd_vel")!=1:
            raise RuntimeError("Check velocity endpoints "+str(names))
        p = data["odom"].pose.pose.position
        if not math.isfinite(p.x+p.y):
            raise RuntimeError("Invalid pose")
        return complex(p.x,p.y)
    spin(3)
    if n.count_publishers("/cmd_vel"):
        raise SystemExit("Another velocity publisher")
    pub = n.create_publisher(Twist,"/cmd_vel",1)
    def interrupt(*args):
        raise KeyboardInterrupt
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
        signal.signal(sig,interrupt)
    spin(1)
    initial = check()
    if peak>.10:
        raise SystemExit("Unstable at rest")
    with (OUT/f"flat_trial_{pid}.csv").open("x",buffering=1) as log:
        log.write("elapsed,scan_m,peak_deg,v\n")
        start = time.monotonic()
        try:
            while time.monotonic()-start<3:
                delta = abs(check()-initial)
                if delta>=.25:
                    break
                cmd = Twist()
                cmd.linear.x = .105
                log.write(f"{time.monotonic()-start},{delta},{math.degrees(peak)},0.105\n")
                pub.publish(cmd)
                spin(.05)
        finally:
            for _ in range(8):
                pub.publish(Twist())
                spin(.05)
            print("STOP. Peak tilt deg:",round(math.degrees(peak),2))
        spin(.6)
        print("Scan displacement m:",round(abs(check()-initial),4))
    n.destroy_node()
    rclpy.shutdown()


if __name__=="__main__":
    os.environ.update(ROS_DOMAIN_ID="71",ROS_AUTOMATIC_DISCOVERY_RANGE="LOCALHOST",GZ_PARTITION="pump01_sim")
    if sys.argv[1:]==["start"]:
        launch()
    elif sys.argv[1:]==["test"]:
        run()
    else:
        raise SystemExit("Use start or test")
