"""Stationary capture and offline replay. No motion commands."""
import sys
import time
from pathlib import Path
import numpy as np
from tread_check import transform, levels, candidate


def report(key, xyz):
    print(key, "finite points", len(xyz), "strict rises", candidate(levels(xyz)))
    x,y,z = xyz.T
    mask = (x>.1)&(x<2.31)&(abs(y)<.4)&(abs(z)<.8)
    if not mask.any():
        print("No samples in forward window")
        return
    grid,_,_ = np.histogram2d(z[mask],x[mask], bins=(40,55),range=((-0.8,.8),(.1,2.3)))
    print("Side view: x 0.1 to 2.3 m, z bin centers (m), # >= 5 points")
    for i,row in reversed(list(enumerate(grid))):
        if row.any():
            print("%+.2f" % (-.78+.04*i), "".join("#" if v>=5 else "." if v else " " for v in row))


def replay(path):
    with np.load(path,allow_pickle=False) as data:
        for key in data.files:
            if key.endswith("_base"):
                report(key,data[key])


def main():
    import rclpy
    from rclpy.time import Time
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import PointCloud2
    from sensor_msgs_py.point_cloud2 import read_points_numpy
    from tf2_ros import Buffer, TransformListener, TransformException
    rclpy.init()
    node = rclpy.create_node("stationary_tread_check")
    buf = Buffer()
    listener = TransformListener(buf,node)
    latest = {}
    topics = ["/d455/points","/velodyne_points/points","/unitree_lidar/points"]
    records = {}
    for topic in topics:
        node.create_subscription(PointCloud2,topic,lambda m,k=topic: latest.update({k:m}),qos_profile_sensor_data)
    start = time.monotonic()
    while time.monotonic()-start<10:
        rclpy.spin_once(node,timeout_sec=.1)
        if len(latest)==len(topics) and time.monotonic()-start>3:
            break
    for topic in topics:
        m = latest.get(topic)
        if m is None:
            print(topic,"missing")
            continue
        try:
            tr = buf.lookup_transform("base_link",m.header.frame_id,Time()).transform
            p = read_points_numpy(m,field_names=["x","y","z"],skip_nans=True).reshape(-1,3)

            key = topic.split("/")[1]
            raw = p[np.isfinite(p).all(axis=1)].astype(np.float32)
            if not len(raw):
                print(topic,"empty")
                continue
            t,q = tr.translation,tr.rotation
            records[key+"_raw"] = raw
            records[key+"_base"] = transform(raw,tr).astype(np.float32)
            records[key+"_frame"] = m.header.frame_id
            records[key+"_stamp_ns"] = m.header.stamp.sec*10**9+m.header.stamp.nanosec
            records[key+"_tf_xyz_xyzw"] = [t.x,t.y,t.z,q.x,q.y,q.z,q.w]
        except (TransformException,ValueError,AssertionError) as exc:
            print(topic,str(exc))
    node.destroy_node()
    rclpy.shutdown()
    if not records:
        raise SystemExit("No usable clouds")
    out = Path("/home/tidop/projects/GitHub_Robotic_VLM/outputs/robotics/unitree_go2")
    out.mkdir(parents=True,exist_ok=True)
    path = out / ("treads_%d.npz" % time.time_ns())
    with path.open("xb") as f:
        np.savez_compressed(f,**records)
    print("Saved",path)
    replay(path)


if __name__=="__main__":
    if len(sys.argv)==2:
        replay(sys.argv[1])
    else:
        main()
