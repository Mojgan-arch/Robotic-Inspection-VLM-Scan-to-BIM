"""Read-only frontier preview. No action client or command publisher."""
import math
import time
from collections import deque
import numpy as np


def window(mask, radius):
    padded = np.pad(mask, radius)
    s = np.pad(padded.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    k = 2 * radius + 1
    return s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]


def preview(grid, start, resolution):
    free = grid == 0
    frontier = free & (window(grid < 0, 1) > 0)
    r = math.ceil(0.45 / resolution)
    clear = window(free, r) == (2*r + 1)**2
    gain = window(frontier, r + math.ceil(0.4 / resolution))
    queue = deque()
    seen = set()
    y, x = start
    h, w = grid.shape
    if 0 <= y < h and 0 <= x < w and clear[y, x]:
        queue.append((y, x, 0))
        seen.add(start)
    best = None
    while queue:
        y, x, steps = queue.popleft()
        distance = steps * resolution
        if distance >= 0.3 and gain[y, x]:
            item = (float(gain[y, x]) / (1 + distance), y, x, distance)
            if best is None or item[0] > best[0]:
                best = item
        for cell in ((y-1,x), (y+1,x), (y,x-1), (y,x+1)):
            if cell not in seen and clear[cell]:
                seen.add(cell)
                queue.append((*cell, steps+1))
    return int(frontier.sum()), len(seen), best


def main():
    import rclpy
    from rclpy.qos import qos_profile_sensor_data, QoSProfile, DurabilityPolicy
    from rclpy.time import Time
    from tf2_ros import Buffer, TransformListener
    from tf2_msgs.msg import TFMessage
    from nav_msgs.msg import OccupancyGrid
    from sensor_msgs.msg import LaserScan

    rclpy.init()
    node = rclpy.create_node("frontier_preview")
    buffer = Buffer()
    listener = TransformListener(buffer, node)
    data, sources = {}, set()

    def track(topic):
        def receive(msg):
            for t in msg.transforms:
                if t.header.frame_id.strip("/") == "map" and t.child_frame_id.strip("/") == "odom":
                    sources.add(topic)
        return receive

    static = QoSProfile(depth=100, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    for topic, qos in [("/tf", qos_profile_sensor_data), ("/tf_static", static)]:
        node.create_subscription(TFMessage, topic, track(topic), qos)
    node.create_subscription(OccupancyGrid, "/map", lambda m: data.update(grid=m), qos_profile_sensor_data)
    node.create_subscription(LaserScan, "/scan", lambda m: data.update(scan=m), qos_profile_sensor_data)
    end = time.monotonic() + 10
    while time.monotonic() < end:
        rclpy.spin_once(node, timeout_sec=0.2)
    print("map->odom channels:", sorted(sources))
    scan = data.get("scan")
    if scan:
        ranges = np.asarray(scan.ranges)
        valid = ranges[np.isfinite(ranges) & (ranges >= scan.range_min) & (ranges <= scan.range_max)]
        print("Beams, valid, under 1m:", len(ranges), len(valid), int((valid < 1).sum()))
    if sources != {"/tf"}:
        print("Check TF ownership before navigation")
    m = data.get("grid")
    if m is None or not buffer.can_transform("map", "base_link", Time()):
        raise SystemExit("Missing map or robot TF")
    a = m.info
    q = a.origin.orientation
    if m.header.frame_id != "map" or max(abs(q.x),abs(q.y),abs(q.z)) > 1e-6:
        raise SystemExit("Expected axis-aligned map")
    p = buffer.lookup_transform("map", "base_link", Time()).transform.translation
    o, s = a.origin.position, a.resolution
    start = (math.floor((p.y-o.y)/s), math.floor((p.x-o.x)/s))
    grid = np.asarray(m.data).reshape(a.height, a.width)
    r = math.ceil(0.45 / s)
    y, x = start
    patch = np.pad(grid.astype(int), r, constant_values=-2)[y:y+2*r+1, x:x+2*r+1]
    if not (0 <= y < a.height and 0 <= x < a.width):
        raise SystemExit("Robot outside map")
    print("Start row,col,value:", y, x, grid[y,x])
    print("Start window free,unknown,positive,outside:",
          *(int(mask.sum()) for mask in (patch==0, patch==-1, patch>0, patch==-2)))
    print("Unknown offsets (row,col) in cells:", (np.argwhere(patch == -1) - r).tolist())
    print("Clear centers anywhere:", int((window(grid==0,r)==(2*r+1)**2).sum()))
    n, count, best = preview(grid, start, s)
    print("Free, occupied, unknown:", *(int((grid == i).sum()) for i in (0,100,-1)))
    print("Frontier cells:", n, "Reachable centers:", count)
    if sources != {"/tf"}:
        print("Candidate withheld: TF unresolved")
    elif best:
        _, y, x, distance = best
        print("Preview only: map x,y and grid path (m):", o.x+(x+.5)*s, o.y+(y+.5)*s, distance)
    else:
        print("No candidate under conservative clearance")
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
