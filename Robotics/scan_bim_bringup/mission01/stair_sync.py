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


def register(points, p):
    rows = faces(points)
    dims = spacing(rows)
    if dims is None:
        return None
    run,rise = dims
    if not (.28<run<.36 and .075<rise<.115):
        return None
    # Nominal standing sensor-independent body height, six-step test fixture.
    index = np.rint((rows[:,2]+.24)/rise).astype(int)
    if min(index)<1 or max(index)>6 or np.any(np.diff(index)!=1):
        return None
    if np.max(abs(rows[:,2]+.24-index*rise))>.036:
        return None
    first = np.median(rows[:,0]-(index-1)*run)
    if not .09<first<1.35:
        return None
    return np.array([p[1]-first,run,rise])


def offsets(stage,p,model):
    if stage=="down":
        # Smooth entry/exit of a nominal descent, front feet reach lower.
        gain = np.clip(min((p[1]-13.35)/.45,(17.15-p[1])/.45),0.,1.)
        return 0.,0.,float(.019*gain)
    if stage!="up" or model is None:
        return 0.,0.,0.
    edge,run,rise = model
    def lift(foot):
        remaining = p[1]-edge+np.arange(6)*run-foot
        # Anticipate only the first front-leg approach by 0.5 s at 0.085 m/s.
        gap = abs(remaining-.025)
        if foot>0 and remaining[0]>.025:
            gap[0] = max(0.,gap[0]-.0425)
        return float(np.clip((.14-np.min(gap))/.07,0,1)*min(.085,rise-.018))
    return lift(.19),lift(-.19),0.


def pair_scan(scan, lidar, stamp, spin, stop):
    target = stamp(scan)
    nearest = lambda: min(lidar,key=lambda m:abs(stamp(m)-target))
    msg = nearest()
    if abs(stamp(msg)-target)>20000000:
        stop()
        for _ in range(12):
            spin(.01)
            msg = nearest()
            if abs(stamp(msg)-target)<=20000000:
                break
    return msg


def matches(scan, cloud, p, model, pitch):
    return not rejection(scan,cloud,p,model,pitch,0,"velodyne")


def rejection(scan, cloud, p, model, pitch, lag, frame):
    if frame!="velodyne":
        return "Laser frame mismatch: "+frame
    if abs(lag)>20:
        return f"Scan/cloud mismatch {lag:.1f} ms"

    # Only explain near rays supported by a 3-D return on a predicted face/tread.
    edge,run,rise = model
    r = np.asarray(scan.ranges)
    a = scan.angle_min+np.arange(len(r))*scan.angle_increment
    hits = np.isfinite(r)&(r>0)&((r<.46)|((abs(a)<.65)&(r<.55)))
    if not hits.any() or np.any(abs(a[hits])>.65) or np.any(r[hits]<.45):
        return "Ray outside allowed stair sector or range"
    x,y,z = cloud.T
    valid = (x>.1)&(x<1.)&(abs(y)<.4)&(abs(z)<.65)
    x,y,z = x[valid],y[valid],z[valid]
    forward = x*math.cos(pitch)+z*math.sin(pitch)
    along = edge-p[1]+forward
    level = np.clip((edge-p[1])/run+.5,0,6)*rise
    height = .24+level+z*math.cos(pitch)-x*math.sin(pitch)
    idx = np.clip(np.floor(along/run)+1,0,6)
    tread = abs(height-idx*rise)<.045
    j = np.clip(np.rint(along/run),0,5)
    face = (abs(along-j*run)<.055)&(height>=j*rise-.045)&(height<=(j+1)*rise+.045)
    expected = (tread|face)&(along>-.055)&(along<6*run+.12)
    if np.any((x<.76)&(abs(y)<.30)&(height>idx*rise+.16)):
        return "High obstacle in center corridor"
    # Verified Velodyne mounting: x=0.20 m and no yaw in base_link.
    for u,v in zip(r[hits]*np.cos(a[hits]),r[hits]*np.sin(a[hits])):
        near = (x-(u+.20))**2+(y-v)**2<.018**2
        if not np.any(near & expected) or np.any(near & ~expected):
            return f"Stair mismatch x={u+.20:.3f} y={v:.3f}, nearby={near.sum()}, inconsistent={(near & ~expected).sum()}"
    return ""


def main():
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data as qos
    from rclpy.time import Time
    from sensor_msgs.msg import PointCloud2, Imu, LaserScan
    from sensor_msgs_py.point_cloud2 import read_points_numpy
    from nav_msgs.msg import Odometry, Path as Track
    from geometry_msgs.msg import Twist, Vector3, PoseStamped
    from tf2_ros import Buffer, TransformListener
    if [os.getenv(k) for k in ("ROS_DOMAIN_ID","GZ_PARTITION","ROS_AUTOMATIC_DISCOVERY_RANGE")]!=["71","pump01_sim","LOCALHOST"]:
        raise SystemExit("Use terrain.sh test")
    pid,mode = (OUT/"active_m01").read_text().split()
    if mode!="flat" or b"baseline.launch.py" not in Path("/proc",pid,"cmdline").read_bytes():
        raise SystemExit("Fresh terrain.sh start required")
    rclpy.init()
    n = rclpy.create_node("stair_walk",parameter_overrides=[Parameter("use_sim_time",value=True)])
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
    vel = n.create_publisher(Twist,"/m01/sim_velocity",1)
    adjust = n.create_publisher(Vector3,"/m01/terrain",1)
    plan = n.create_publisher(Track,"/stairs_plan",1)
    track = n.create_publisher(Track,"/stairs_track",1)
    def spin(dt):
        end = time.monotonic()+dt
        while time.monotonic()<end:
            rclpy.spin_once(n,timeout_sec=.01)
    def send(v=0.,w=0.,lift=(0.,0.,0.)):
        adjust.publish(Vector3(x=lift[0],y=lift[1],z=lift[2]))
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
        for topic in ("/m01/sim_velocity","/m01/terrain"):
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
    initial,_ = read()
    line = [initial[:2]]+[projected(initial,START,(x,y,0))[:2] for _,x,y in STAIRS]
    print("Green plan: stairs, landing, ramp. Enter only for isolated simulation.")
    while not select.select([sys.stdin],[],[],0)[0]:
        draw(plan,line)
        spin(.15)
    if sys.stdin.readline()!="\n" or tilt_of(data["imu"].orientation)>.1:
        return
    history = [initial[:2]]
    model = None
    last = n.get_clock().now().nanoseconds
    next_sample = 16.04
    log = (OUT/f"terrain_{pid}.csv").open("x",buffering=1)
    log.write("stamp_ns,stage,x,y,yaw,pitch,v,w,front,rear,drop,guard\n")
    try:
        for stage,x,y in STAIRS:
            print("Stage",stage)
            best,progress = float("inf"),time.monotonic()
            deadline = progress+150
            while True:
                spin(.06)
                raw,pitch,last = advance(last,history[-1],read,
                    lambda: n.get_clock().now().nanoseconds,spin,send)
                tick = last
                p = projected(START,initial,raw)
                history.append(raw[:2])
                v,w,done = steer(p,(x,y),True)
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
                        file = OUT/f"stop_{pid}_{stamp(scan)}.npz"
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
                lift = offsets(stage,p,model)
                if stage in ("up","down"):
                    v = min(v,.085)
                send(v,w,lift)
                if lift[0]>0 and len(history)%5==0:
                    print("Requested extra lift (mm)",np.round(np.array(lift[:2])*1000,1))
                log.write(",".join(map(str,[tick,stage,*p,pitch,v,w,*lift,block or "clear"]))+"\n")
                if len(history)%6==0:
                    draw(plan,line)
                    draw(track,history[::3]+[raw[:2]])
        print("Planar route finished. Verify the independent height trace.")
    finally:
        for _ in range(8):
            send()
            spin(.05)
        log.close()
        n.destroy_node()
        rclpy.shutdown()


def advance(last, previous, read, clock, spin, stop, wall=time.monotonic):
    deadline = wall()+.75
    while True:
        raw,pitch = read()
        tick = clock()
        jump = math.dist(raw[:2],previous)
        if tick<last:
            raise RuntimeError(f"Clock reversed: {last} -> {tick} ns")
        if not math.isfinite(jump) or jump>.16:
            raise RuntimeError(f"Odometry jump {jump:.4f} m: {previous} -> {raw[:2]}")
        if tick>last:
            return raw,pitch,tick
        stop()
        if wall()>=deadline:
            raise RuntimeError(f"Clock stalled at {tick} ns for 0.75 wall seconds")
        spin(.02)


def timing_issue(key, imu_ns, odom_ns):
    if abs(key-imu_ns)>20000000:
        return f"IMU offset {(imu_ns-key)/1e6:.1f} ms"
    if abs(key-odom_ns)>110000000:
        return f"Odometry offset {(odom_ns-key)/1e6:.1f} ms"
    return ""


def align(key, samples, stamp, initial):
    imu,odom = [min(samples[k],key=lambda m:abs(stamp(m)-key)) for k in ("imu","odom")]
    q = imu.orientation
    if tilt_of(q)>.48:
        raise RuntimeError("Scan-time tilt guard")
    pitch = math.asin(np.clip(2*(q.w*q.y-q.z*q.x),-1,1))
    m = odom.pose.pose
    raw = (m.position.x,m.position.y,2*math.atan2(m.orientation.z,m.orientation.w))
    if not all(map(math.isfinite,raw)):
        raise RuntimeError("Invalid scan-time pose")
    return projected(START,initial,raw),pitch,stamp(imu),stamp(odom)


if __name__=="__main__":
    main()
