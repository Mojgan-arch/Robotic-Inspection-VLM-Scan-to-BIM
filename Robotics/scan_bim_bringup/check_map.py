import math
import time
import rclpy
from nav_msgs.msg import OccupancyGrid
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data
from tf2_ros import Buffer, TransformListener
from rclpy.time import Time


def main():
    rclpy.init()
    node = rclpy.create_node("scan_bim_map_check")
    buffer = Buffer()
    listener = TransformListener(buffer, node)
    data = {}
    node.create_subscription(LaserScan, "/scan", lambda m: data.update(scan=m), qos_profile_sensor_data)
    node.create_subscription(OccupancyGrid, "/map", lambda m: data.update(grid=m), qos_profile_sensor_data)
    pairs = [("odom", "base_link"), ("base_link", "velodyne"), ("map", "odom")]
    end = time.monotonic() + 25
    while time.monotonic() < end:
        rclpy.spin_once(node, timeout_sec=0.2)
        if len(data) == 2 and all(buffer.can_transform(a, b, Time()) for a, b in pairs):
            break
    for a, b in pairs:
        print(a, b, buffer.can_transform(a, b, Time()))
    scan, grid = data.get("scan"), data.get("grid")
    print("Finite beams:", sum(map(math.isfinite, scan.ranges)) if scan else "no scan")
    if grid:
        print("Map:", grid.header.frame_id, grid.info.width, grid.info.height,
              "m/cell:", grid.info.resolution, "known cells:", len(grid.data)-grid.data.count(-1))
    else:
        print("No live map received")
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
