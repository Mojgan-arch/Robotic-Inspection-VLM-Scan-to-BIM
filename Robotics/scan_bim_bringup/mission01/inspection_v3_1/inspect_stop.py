"""Read-only live diagnostic for an already stopped simulated Go2."""
import math
import time
import numpy as np


def distances(scan):
    r = np.asarray(scan.ranges)
    a = scan.angle_min + np.arange(len(r))*scan.angle_increment
    ok = np.isfinite(r) & (r > 0)
    front = ok & (np.abs(a) < .65)
    return int(ok.sum()), int(front.sum()), float(r[ok].min(initial=np.inf)), float(r[front].min(initial=np.inf))


def reason(stats, terrain, moving):
    count, front, nearest, ahead = stats
    if count < 100 or front < 6:
        return "Sparse scan"
    if nearest < .46:
        return "Close obstacle"
    if moving and ahead < (.55 if terrain else .73):
        return "Approach blocked"
    return ""


def main():
    import rclpy
    from sensor_msgs.msg import LaserScan
    from rclpy.qos import qos_profile_sensor_data
    rclpy.init()
    node = rclpy.create_node("inspect_stopped_go2")
    samples = []
    node.create_subscription(LaserScan, "/scan", lambda m: samples.append(distances(m)), qos_profile_sensor_data)
    end = time.monotonic()+8
    while time.monotonic()<end and len(samples)<20:
        rclpy.spin_once(node,timeout_sec=.15)
    print("Velocity publishers:", [e.node_name for e in node.get_publishers_info_by_topic("/cmd_vel")])
    if samples:
        from collections import Counter
        print("Latest valid, front, nearest_m, front_m:",samples[-1])
        print("Current forward terrain checks:",dict(Counter(reason(s,True,True) or "clear" for s in samples)))
    else:
        print("No scan received")
    node.destroy_node()
    rclpy.shutdown()


if __name__=="__main__":
    main()
