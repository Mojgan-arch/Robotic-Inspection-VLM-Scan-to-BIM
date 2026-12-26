"""Simulation-only route. All positions are estimates, never Gazebo truth."""
import math
import os
import sys
import time
import signal
import select
import numpy as np
from pathlib import Path
from flat_check import OUT, tilt_of
from riser_profile import faces, spacing
from route import projected, steer, STAIRS
from inspect_stop import distances, reason
from tread_check import transform

START = (19.85,17.1,-math.pi/2)


from stair_sync import register, pair_scan, rejection, timing_issue, align, advance
from gait_v2 import LEGS, Feedback, attitude


def main():
    from geometry_msgs.msg import Point32, Polygon
    from ros_gz_interfaces.msg import Contacts
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data as qos
    from rclpy.time import Time
    from sensor_msgs.msg import PointCloud2, Imu, LaserScan
    from sensor_msgs_py.point_cloud2 import read_points_numpy
    from nav_msgs.msg import Odometry, Path as Track
    from geometry_msgs.msg import Twist, PoseStamped
    from tf2_ros import Buffer, TransformListener
    if [os.getenv(k) for k in ("ROS_DOMAIN_ID","GZ_PARTITION","ROS_AUTOMATIC_DISCOVERY_RANGE")]!=["71","pump01_sim","LOCALHOST"]:
        raise SystemExit("Use v2.sh test")
    pid,mode = (OUT/"active_v2").read_text().split()
    if mode!="v2" or b"v2.launch.py" not in Path("/proc",pid,"cmdline").read_bytes():
        raise SystemExit("Fresh v2.sh start required")
    rclpy.init()
    n = rclpy.create_node("stair_walk_v2",parameter_overrides=[Parameter("use_sim_time",value=True)])
    buf = Buffer()
    listener = TransformListener(buf,n)
    data = {}
    lidar = []
    samples = {"imu": [], "odom": []}
    paired = {}
    def store(k,m):
        data[k] = m
        if k in samples:
            samples[k].append(m)
            del samples[k][:-256]
        if k=="lidar":
            lidar.append(m)
            del lidar[:-20]
    for k,t,cls in [("cam","/d455/points",PointCloud2),("lidar","/velodyne_points/points",PointCloud2),
                    ("odom","/go2_scan_odom",Odometry),("scan","/scan",LaserScan),("imu","/imu/data",Imu)]:
        n.create_subscription(cls,t,lambda m,k=k:store(k,m),qos)
    vel = n.create_publisher(Twist,"/m01/v2/velocity",1)
    adjust = n.create_publisher(Polygon,"/m01/v2/feet",1)
    plan = n.create_publisher(Track,"/stairs_plan",1)
    track = n.create_publisher(Track,"/stairs_track",1)
    def spin(dt):
        end = time.monotonic()+dt
        while time.monotonic()<end:
            rclpy.spin_once(n,timeout_sec=.01)
    feedback = Feedback()
    touched = np.full(4,-np.inf)
    def touch(i,m):
        if len(m.contacts):
            now = n.get_clock().now().nanoseconds
            t = stamp(m) if hasattr(m,"header") else 0
            touched[i] = (t if t else now)*1e-9
    for i,leg in enumerate(LEGS):
        n.create_subscription(Contacts,"/m01/v2/"+leg,lambda m,i=i:touch(i,m),
                              QoSProfile(depth=1,reliability=ReliabilityPolicy.BEST_EFFORT))
    def state():
        now = n.get_clock().now().nanoseconds*1e-9
        contacts = (now-touched>=-.03)&(now-touched<.065)
        feet = []
        for leg in LEGS:
            tr = buf.lookup_transform("base_link",leg+"_foot_link",Time())
            if not tr.header.stamp.sec and not tr.header.stamp.nanosec or abs(now-stamp(tr)*1e-9)>.30:
                raise RuntimeError("Stale foot TF "+leg)
            t = tr.transform.translation
            feet.append((t.x,t.y,t.z))
        return np.array(feet),contacts
    def send(v=0.,w=0.,control=None):
        if control is None:
            control = np.zeros((5,3))
            feedback.v = 0.
        targets = Polygon()
        targets.points = [Point32(x=float(x),y=float(y),z=float(z)) for x,y,z in control]
        adjust.publish(targets)
        m = Twist()
        m.linear.x,m.angular.z = float(v),float(w)
        vel.publish(m)
    def stamp(m):
        return Time.from_msg(m.header.stamp).nanoseconds
    def points(m):
        tr = buf.lookup_transform("base_link",m.header.frame_id,Time()).transform
        raw = read_points_numpy(m,field_names=["x","y","z"],skip_nans=True).reshape(-1,3)
        if m.header.frame_id=="velodyne" and (abs(tr.translation.x-.20)>.002 or abs(tr.translation.y)>.002 or abs(tr.rotation.w)<.99999):
            raise RuntimeError("Unexpected laser mounting")
        return transform(raw[np.isfinite(raw).all(axis=1)],tr)
    def read():
        for topic in ("/m01/v2/velocity","/m01/v2/feet"):
            if [e.node_name for e in n.get_subscriptions_info_by_topic(topic)]!=["quadruped_controller_node"] or n.count_publishers(topic)!=1:
                raise RuntimeError("Check isolated overlay "+topic)
        now = n.get_clock().now().nanoseconds
        for k in ("imu","scan","odom","lidar"):
            if k not in data or not now or abs(now-stamp(data[k]))>600000000:
                raise RuntimeError("Missing or stale "+k)
        q = data["imu"].orientation
        if tilt_of(q)>.48:
            raise RuntimeError("Tilt guard")
        pitch = math.asin(np.clip(2*(q.w*q.y-q.z*q.x),-1,1))
        m = data["odom"].pose.pose
        raw = (m.position.x,m.position.y,2*math.atan2(m.orientation.z,m.orientation.w))
        if not all(map(math.isfinite,raw)):
            raise RuntimeError("Invalid pose")
        return raw,pitch
    def draw(pub,xy):
        m = Track()
        m.header.frame_id = "scan_odom"
        m.header.stamp = n.get_clock().now().to_msg()
        for x,y in xy:
            a = PoseStamped()
            a.header = m.header
            a.pose.position.x,a.pose.position.y = float(x),float(y)
            a.pose.orientation.w = 1.
            m.poses.append(a)
        pub.publish(m)
    def interrupt(*args):
        raise KeyboardInterrupt
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
        signal.signal(sig,interrupt)
    spin(4)
    feet,contacts = state()
    print("Foot contacts LF RF LH RH",contacts,"body XYZ",feet)
    if not all(contacts):
        raise SystemExit("No motion: check foot_bridge and /m01/v2 contact topics")
    initial,_ = read()
    if sys.argv[1:]==["check"]:
        print("V2 stationary check passed. No motion requested.")
        n.destroy_node()
        rclpy.shutdown()
        return
    line = [initial[:2]]+[projected(initial,START,(x,y,0))[:2] for _,x,y in STAIRS]
    print("Green plan: stairs, landing, ramp. Enter only for isolated simulation.")
    while not select.select([sys.stdin],[],[],0)[0]:
        draw(plan,line)
        spin(.15)
    if sys.stdin.readline()!="\n" or tilt_of(data["imu"].orientation)>.1:
        return
    if not all(state()[1]):
        raise SystemExit("Contacts lost during preview")
    history = [initial[:2]]
    model = None
    last = n.get_clock().now().nanoseconds
    next_sample = 16.04
    log = (OUT/f"v2_{pid}.csv").open("x",buffering=1)
    import json
    trace = (OUT/f"v2_state_{pid}.jsonl").open("x",buffering=1)
    log.write("stamp_ns,stage,x,y,yaw,pitch,v,w,front,rear,shift_x,guard\n")
    try:
        for stage,x,y in STAIRS:
            print("Stage",stage)
            feedback = Feedback()
            best,progress = float("inf"),time.monotonic()
            deadline = progress+150
            while True:
                spin(.04)
                raw,pitch,last = advance(last,history[-1],read,
                    lambda: n.get_clock().now().nanoseconds,spin,send)
                tick = last
                p = projected(START,initial,raw)
                history.append(raw[:2])
                feet,contacts = state()
                imu = data["imu"]
                rates = imu.angular_velocity
                angles = attitude(imu.orientation)
                v,w,done,control = feedback.update(tick*1e-9,stage,p,(x,y),model,
                    feet[:,:2],contacts,angles,(rates.x,rates.y))
                trace.write(json.dumps(dict(ns=tick,stage=stage,estimated=p,angles=angles,
                    feet=feet.tolist(),contacts=contacts.tolist(),proposed=control.tolist(),
                    speed=v,yaw_rate=w,model=None if model is None else model.tolist()))+"\n")
                if done:
                    send()
                    spin(.4)
                    break
                error = abs(p[1]-y) if stage=="cross" else abs(p[0]-x)
                if error>.16:
                    raise RuntimeError("Outside corridor")
                remain = math.dist(p[:2],(x,y))
                if remain<best-.04:
                    best,progress = remain,time.monotonic()
                if time.monotonic()-progress>16 or time.monotonic()>deadline:
                    raise RuntimeError("Progress timeout")
                if stage=="up" and model is None and p[1]<next_sample:
                    send()
                    spin(.8)
                    profiles = []
                    seen = set()
                    for _ in range(12):
                        spin(.13)
                        raw,_ = read()
                        cam = data.get("cam")
                        if cam is None or stamp(cam) in seen or abs(n.get_clock().now().nanoseconds-stamp(cam))>500000000:
                            continue
                        seen.add(stamp(cam))
                        result = register(points(cam),projected(START,initial,raw))
                        if result is not None:
                            profiles.append(result)
                        if len(profiles)==3:
                            break
                    if len(profiles)<3 or np.any(np.ptp(profiles,axis=0)>[.065,.025,.018]):
                        if p[1] > 15.72 and not reason(distances(data["scan"]),True,True):
                            next_sample = p[1]-.12
                            print("Insufficient profile, next guarded view",next_sample)
                            continue
                        raise RuntimeError("No consistent live stair profile")
                    model = np.median(profiles,axis=0)
                    print("First edge y, run, rise",model)
                    continue
                scan = data["scan"]
                block = reason(distances(scan),True,bool(v))
                if block:
                    if not v or stage!="up" or model is None or block=="Sparse scan" or scan.header.frame_id!="velodyne":
                        raise RuntimeError(block)
                    cloud = pair_scan(scan,lidar,stamp,spin,send)
                    xyz = points(cloud) if cloud.header.frame_id=="velodyne" else np.empty((0,3))
                    lag = (stamp(cloud)-stamp(scan))/1e6
                    key = stamp(scan)
                    if key not in paired:
                        paired.clear()
                        for _ in range(8):
                            if all(samples[k] and stamp(samples[k][-1])>=key for k in samples):
                                break
                            spin(.005)
                        paired[key] = align(key,samples,stamp,initial)
                    sync_pose,sync_pitch,imu_ns,odom_ns = paired[key]
                    issue = timing_issue(key,imu_ns,odom_ns) or rejection(
                        scan,xyz,sync_pose,model,sync_pitch,lag,cloud.header.frame_id)
                    if issue:
                        send()
                        file = OUT/f"v2stop_{pid}_{stamp(scan)}.npz"
                        with file.open("xb") as stream:
                            np.savez_compressed(stream,cloud=xyz,ranges=np.asarray(scan.ranges),
                                angles=[scan.angle_min,scan.angle_increment],pose=sync_pose,model=model,
                                pitch=sync_pitch,imu_ns=imu_ns,odom_ns=odom_ns,
                                latest_pose=p,latest_pitch=pitch,lag_ms=lag,frame=cloud.header.frame_id,
                                scan_ns=stamp(scan),cloud_ns=stamp(cloud))
                        print("STOP evidence",file,flush=True)
                        raise RuntimeError(issue)
                    if data["scan"] is not scan:
                        send()
                        continue
                    read()
                if stage=="up" and model is None and p[1]<15.70:
                    raise RuntimeError("Stair profile required")
                send(v,w,control)
                lift = (max(control[:2,1]),max(control[2:4,1]),control[4,0])
                log.write(",".join(map(str,[tick,stage,*p,pitch,v,w,*lift,block or "clear"]))+"\n")
                if len(history)%6==0:
                    draw(plan,line)
                    draw(track,history[::3]+[raw[:2]])
        print("Planar route finished. Verify the independent height trace.")
    finally:
        last_imu = data["imu"]
        stop_contacts = touched.copy()
        for _ in range(8):
            send()
            spin(.05)
        try:
            q = last_imu.orientation
            trace.write(json.dumps(dict(stop=str(sys.exc_info()[1]),imu_ns=stamp(last_imu),
                quaternion=[q.x,q.y,q.z,q.w],angles=attitude(q),contact_stamps=stop_contacts.tolist()))+"\n")
        finally:
            trace.close()
        log.close()
        n.destroy_node()
        rclpy.shutdown()



if __name__=="__main__":
    main()
