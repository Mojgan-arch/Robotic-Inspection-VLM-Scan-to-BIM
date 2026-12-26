"""Read-only stationary Gazebo profile. Never sends commands."""
import time
import numpy as np


def levels(points):
    x,y,z = points.T
    rows = []
    for i in range(2, 46):
        mask = (x>=i*.05)&(x<(i+1)*.05)&(abs(y)<.21)&(abs(z)<.9)
        sides = [z[mask & (y*sign>.02)] for sign in (-1,1)]
        if min(map(len,sides))<5:
            continue
        lo,hi = [np.percentile(s,[10,90]) for s in sides]
        a,b = map(np.median,sides)
        if max(lo[1]-lo[0],hi[1]-hi[0],abs(a-b))>.035:
            continue
        rows.append((i,(a+b)/2))
    groups = []
    for i,h in rows:
        if not groups or i!=groups[-1][-1][0]+1 or abs(h-groups[-1][0][1])>.025:
            groups.append([])
        groups[-1].append((i,h))
    return np.array([[g[0][0]*.05,(g[-1][0]+1)*.05,np.median([h for _,h in g])]
                     for g in groups if len(g)>=2]).reshape(-1,3)


def candidate(bands):
    for i in range(len(bands)-2):
        triple = bands[i:i+3]
        rises = np.diff(triple[:,2])
        gaps = triple[1:,0]-triple[:-1,1]
        if (np.all((rises>=.06)&(rises<=.18)) and abs(np.diff(rises)[0])<=.035
                and max(gaps)<=.151):
            return np.round(rises,3).tolist()
    return None


def transform(points, tr):
    q,t = tr.rotation,tr.translation
    axis = np.array([q.x,q.y,q.z])
    cross = 2*np.cross(axis,points)
    return points+q.w*cross+np.cross(axis,cross)+[t.x,t.y,t.z]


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
    topics = ["/d455/points","/velodyne_points/points"]
    for topic in topics:
        node.create_subscription(PointCloud2,topic,lambda m,k=topic: latest.update({k:m}),qos_profile_sensor_data)
    start = time.monotonic()
    while time.monotonic()-start<10:
        rclpy.spin_once(node,timeout_sec=.1)
        if len(latest)==2 and time.monotonic()-start>3:
            break
    for topic in topics:
        m = latest.get(topic)
        if m is None:
            print(topic,"missing")
            continue
        try:
            tr = buf.lookup_transform("base_link",m.header.frame_id,Time()).transform
            p = read_points_numpy(m,field_names=["x","y","z"],skip_nans=True).reshape(-1,3)
            p = transform(p[np.isfinite(p).all(axis=1)],tr)
            bands = levels(p)
            print(topic,m.header.frame_id,"points",len(p),"base_link x_start x_end z (m)")
            print(np.round(bands,3))
            print("Candidate rises (m):",candidate(bands))
        except (TransformException,ValueError,AssertionError) as exc:
            print(topic,str(exc))
    node.destroy_node()
    rclpy.shutdown()


if __name__=="__main__":
    main()
