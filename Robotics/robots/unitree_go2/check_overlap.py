"""Read-only stationary cloud overlap diagnostic for ROS 2 Jazzy."""
import time
import numpy as np

TOPICS = ("/unitree_lidar/points", "/velodyne_points/points", "/d455/points")


def voxels(points, transform, size):
    q = transform.rotation
    x, y, z, w = q.x, q.y, q.z, q.w
    t = transform.translation
    skew = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    rotation = np.eye(3) + 2 * (w * skew + skew @ skew)
    valid = points[np.isfinite(points).all(axis=1)]
    body = valid @ rotation.T + [t.x, t.y, t.z]
    return set(map(tuple, np.floor(body / size).astype(np.int64)))


def main():
    import rclpy
    from rclpy.qos import qos_profile_sensor_data
    from rclpy.time import Time
    from sensor_msgs.msg import PointCloud2
    from sensor_msgs_py import point_cloud2
    from tf2_ros import Buffer, TransformListener

    rclpy.init()
    node = rclpy.create_node("go2_overlap_check")
    buffer = Buffer()
    listener = TransformListener(buffer, node)
    latest = {}
    for topic in TOPICS:
        node.create_subscription(PointCloud2, topic,
            lambda msg, key=topic: latest.update({key: msg}), qos_profile_sensor_data)
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            if len(latest) == 3 and all(buffer.can_transform(
                    "base_link", m.header.frame_id, Time()) for m in latest.values()):
                break
        else:
            raise SystemExit("Missing cloud or TF. Received: " + str(list(latest)))
        clouds = []
        stamps = []
        for topic in TOPICS:
            m = latest[topic]
            stamp = Time.from_msg(m.header.stamp).nanoseconds
            stamps.append(stamp)
            tf = buffer.lookup_transform("base_link", m.header.frame_id, Time())
            xyz = point_cloud2.read_points_numpy(m, field_names=["x", "y", "z"])
            clouds.append((xyz.reshape(-1, 3), tf.transform))
            print(topic, m.header.frame_id, stamp)
        print("Stamp spread (ms):", (max(stamps)-min(stamps))/1e6)
        for size in (0.10, 0.20):
            sets = [voxels(p, t, size) for p, t in clouds]
            print("Cell size (m):", size, "Occupied:", list(map(len, sets)))
            for i, j in ((0, 1), (0, 2), (1, 2)):
                common = len(sets[i] & sets[j])
                print(TOPICS[i], TOPICS[j], "shared:", common,
                      "fractions:", [round(common/len(s), 4) if s else None
                                     for s in (sets[i], sets[j])])
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
