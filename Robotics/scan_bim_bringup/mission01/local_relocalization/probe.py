"""Read-only registration probe for the interrupted Gazebo episode."""
import hashlib, io, math, os, time, zipfile
from pathlib import Path
import numpy as np

EP="guided_20261223_170637"
SHA="551984b1fe081c8d353fe715b75f38b950443a976d0fae5506579a398df448fb"


def reference(root):
    data=(root/EP/"onboard.zip").read_bytes()
    if hashlib.sha256(data).hexdigest()!=SHA:
        raise ValueError("Wrong source episode")
    with zipfile.ZipFile(io.BytesIO(data)) as z, np.load(io.BytesIO(z.read("scan_A.npz")),allow_pickle=False) as a:
        key="velodyne_points_points"
        if str(a[key+"_frame"])!="velodyne":
            raise ValueError("Frame mismatch")
        return a[key],a[key+"_pose"]


def world(points,pose):
    x,y,z,w=pose[3:]
    skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    if not np.isfinite(pose).all() or abs(np.linalg.norm(pose[3:])-1)>.01:
        raise ValueError("Invalid pose")
    valid=np.isfinite(points).all(axis=1)
    distance=np.linalg.norm(points,axis=1)
    q=points[valid&(distance>.6)&(distance<9)]@(np.eye(3)+2*w*skew+2*skew@skew).T+pose[:3]
    q=q[q[:,2]>.12]
    if len(q)<250:
        raise ValueError("Insufficient non-floor points")
    return q


def match(a,b):
    # Coarse translation diagnostic at fixed TF orientation.
    origin=np.minimum(a.min(0),b.min(0))-1
    def keys(q):
        return np.unique(np.floor((q-origin)/.10).astype(np.int64)@np.array([1000000,1000,1]))
    ref=keys(a)
    cur=keys(b)
    scores={}
    for i in range(-3,4):
        for j in range(-3,4):
            scores[i,j]=len(np.intersect1d(ref,cur+i*1000000+j*1000,assume_unique=True))/min(len(ref),len(cur))
    k=max(scores,key=scores.get)
    return np.array([k[0]*.1,k[1]*.1,scores[0,0],scores[k]])


def main():
    if os.getenv("ROS_DOMAIN_ID")!="71" or os.getenv("GZ_PARTITION")!="pump01_sim" or os.getenv("ROS_AUTOMATIC_DISCOVERY_RANGE")!="LOCALHOST":
        raise RuntimeError("Use probe.sh in the isolated simulator")
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.time import Time
    from rclpy.qos import qos_profile_sensor_data as qos
    from tf2_ros import Buffer, TransformListener
    from sensor_msgs.msg import PointCloud2
    from sensor_msgs_py import point_cloud2
    from nav_msgs.msg import Odometry
    from collections import deque
    root=Path.home()/"projects/GitHub_Robotic_VLM/outputs/robotics/unitree_go2"
    ref=world(*reference(root))
    rclpy.init()
    n=rclpy.create_node("stationary_registration",parameter_overrides=[Parameter("use_sim_time",value=True)])
    buf=Buffer()
    listener=TransformListener(buf,n)
    clouds,odom=deque(maxlen=8),deque(maxlen=20)
    n.create_subscription(PointCloud2,"/velodyne_points/points",lambda msg: clouds.append(msg),qos)
    n.create_subscription(Odometry,"/go2_scan_odom",lambda msg: odom.append(msg),qos)
    stamps=[]
    out={}
    end=time.monotonic()+30
    def stamp(m):
        return Time.from_msg(m.header.stamp).nanoseconds
    try:
        while len(stamps)<5 and time.monotonic()<end:
            rclpy.spin_once(n,timeout_sec=.05)
            if not odom or not clouds:
                continue
            m=clouds[0]
            t=stamp(m)
            now=n.get_clock().now().nanoseconds
            if t<=757145000000 or (stamps and t-stamps[-1]<200000000) or now-t>500000000:
                clouds.popleft()
                continue
            o=min(odom,key=lambda x:abs(stamp(x)-t))
            if abs(stamp(o)-t)>50000000 or not 0<=now-t<=500000000:
                continue
            if (m.header.frame_id,o.header.frame_id,o.child_frame_id)!=("velodyne","scan_odom","base_link"):
                raise RuntimeError("Unexpected frames")
            at=Time.from_msg(m.header.stamp)
            if not buf.can_transform("scan_odom","velodyne",at):
                continue
            tr=buf.lookup_transform("scan_odom","velodyne",at).transform
            def pose(p,q):
                return np.array([p.x,p.y,p.z,q.x,q.y,q.z,q.w])
            lidar=pose(tr.translation,tr.rotation)
            body=pose(o.pose.pose.position,o.pose.pose.orientation)
            xyz=point_cloud2.read_points_numpy(m,field_names=["x","y","z"]).reshape(-1,3)
            result=match(ref,world(xyz,lidar))
            key=str(len(stamps))
            out.update({"xyz"+key:xyz,"lidar"+key:lidar,"body"+key:body,"odom_ns"+key:stamp(o),"score"+key:result})
            stamps.append(t)
            clouds.popleft()
            print("Sample",len(stamps),"dx dy overlap best",result.round(4),flush=True)
        if len(stamps)!=5:
            raise RuntimeError("No five matched frames. Check clock, TF and odometry.")
        dest=root/("probe_"+str(time.time_ns())+".npz")
        np.savez_compressed(dest,episode=EP,source_sha=SHA,stamp_ns=stamps,**out)
        print("Transfer",dest)
    finally:
        n.destroy_node()
        rclpy.shutdown()


if __name__=="__main__":
    main()
