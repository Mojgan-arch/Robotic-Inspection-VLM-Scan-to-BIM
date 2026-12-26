"""Simulation-only route tracker and stationary ROS evidence capture."""
import math
import os
import signal
import sys
import time
from pathlib import Path
import numpy as np
from route import OUT, STAIRS, BACK, steer, projected, angle


def main():
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data as sensor
    from rclpy.time import Time
    from nav_msgs.msg import Odometry
    from sensor_msgs.msg import LaserScan, Imu, Image, CameraInfo, PointCloud2
    from sensor_msgs_py import point_cloud2
    from geometry_msgs.msg import Twist
    from tf2_ros import Buffer, TransformListener
    probe = sys.argv[1]=="probe"
    mode = "stairs" if probe else "full"
    if os.getenv("ROS_DOMAIN_ID")!="71" or os.getenv("GZ_PARTITION")!="pump01_sim":
        raise SystemExit("Use isolated mission launcher")
    root = Path.cwd().parent/"outputs/robotics/unitree_go2"
    pid, launched = (root/"active_m01").read_text().split()
    if launched!=mode or b"terrain.launch.py" not in Path("/proc",pid,"cmdline").read_bytes():
        raise SystemExit("Wrong simulator mode or stale launcher")
    dest = root/time.strftime(mode+"_%Y%m%d_%H%M%S")
    dest.mkdir()
    print("Output",dest)
    rclpy.init(args=[])
    n = rclpy.create_node("mission01",parameter_overrides=[Parameter("use_sim_time",value=True)])
    buf = Buffer()
    listener = TransformListener(buf,n)
    data = {}
    def receive(key):
        def store(m):
            data[key] = m
        return store
    for topic,cls in [("/scan",LaserScan),("/imu/data",Imu),("/go2_scan_odom",Odometry)]:
        n.create_subscription(cls,topic,receive(topic),sensor)
    def spin(sec):
        end = time.monotonic()+sec
        while time.monotonic()<end:
            rclpy.spin_once(n,timeout_sec=.015)
    interrupted = []
    events = (dest/"events.log").open("x",buffering=1)
    def stop_signal(signum,frame):
        signal.signal(signum,signal.SIG_IGN)
        interrupted.append(signal.Signals(signum).name)
        raise KeyboardInterrupt
    signal.signal(signal.SIGHUP,stop_signal)
    signal.signal(signal.SIGINT,stop_signal)
    signal.signal(signal.SIGTERM,stop_signal)
    spin(4)
    if n.count_publishers("/cmd_vel"):
        raise SystemExit("Another velocity publisher exists")
    pub = n.create_publisher(Twist,"/cmd_vel",1)
    log = (dest/"travel.csv").open("x",buffering=1)
    log.write("stamp_ns,stage,x,y,yaw,tilt,v,w\n")
    def stop():
        for _ in range(6):
            pub.publish(Twist())
            spin(.05)
    def read():
        endpoints = sorted(e.node_name for e in n.get_subscriptions_info_by_topic("/cmd_vel"))
        if endpoints!=["gazebo_bridge","quadruped_controller_node"] or n.count_publishers("/cmd_vel")!=1:
            raise RuntimeError("Unexpected velocity graph "+str(endpoints))
        now = n.get_clock().now().nanoseconds
        for key in ("/scan","/imu/data","/go2_scan_odom"):
            if key not in data or not now or abs(now-Time.from_msg(data[key].header.stamp).nanoseconds)>600000000:
                raise RuntimeError("Missing or stale "+key)
        q = data["/imu/data"].orientation
        if not .95 < q.x*q.x+q.y*q.y+q.z*q.z+q.w*q.w < 1.05:
            raise RuntimeError("Invalid IMU")
        tilt = math.acos(np.clip(1-2*(q.x*q.x+q.y*q.y),-1,1))
        if tilt>.48:
            raise RuntimeError("Excessive tilt")
        pose = data["/go2_scan_odom"].pose.pose
        q = pose.orientation
        f = (pose.position.x,pose.position.y,2*math.atan2(q.z,q.w))
        if not all(map(math.isfinite,f)):
            raise RuntimeError("Invalid odometry")
        return f,tilt,now
    def drive(label,target,face=None):
        terrain = label in ("up","down","cross")
        best = math.inf
        updated = last_clock = time.monotonic()
        prior = 0
        printed = 0
        start = projected(anchor,initial,read()[0])
        while True:
            spin(.07)
            raw,tilt,stamp = read()
            now = time.monotonic()
            if stamp>prior:
                prior,last_clock = stamp,now
            if now-last_clock>.65:
                raise RuntimeError("Clock stopped")
            if now-updated>12:
                raise RuntimeError("No progress")
            if now>deadline:
                raise RuntimeError("Run timeout")
            p = projected(anchor,initial,raw)
            v,w,done = steer(p,target,terrain,face)
            if done:
                stop()
                return
            remaining = math.dist(p[:2],target) if face is None else abs(angle(face-p[2]))
            if remaining<best-.035:
                updated,best = now,remaining
            if face is None:
                dx,dy = target[0]-start[0],target[1]-start[1]
                err = abs(dx*(p[1]-start[1])-dy*(p[0]-start[0]))/max(.01,math.hypot(dx,dy))
                if err>(.15 if terrain else .25):
                    raise RuntimeError("Cross-track error")
            if label in ("up","down") and (abs(p[0]-target[0])>.16 or (abs(w)>.24 and remaining>.35)):
                raise RuntimeError("Lost terrain alignment")
            from inspect_stop import distances, reason
            stats = distances(data["/scan"])
            block = reason(stats,terrain,bool(v))
            events.write(f"{stamp} {label} valid,front,nearest_m,ahead_m={stats} {block}\n")
            if block:
                raise RuntimeError(block)
            cmd = Twist()
            cmd.linear.x,cmd.angular.z = float(v),float(w)
            pub.publish(cmd)
            log.write(f"{stamp},{label},{p[0]},{p[1]},{p[2]},{tilt},{v},{w}\n")
            if now-printed>1:
                print(label,"estimated",np.round(p,3),"remaining",round(remaining,3))
                printed=now
    def capture(label):
        topics = {"/d455/image":Image,"/d455/depth_image":Image,"/d455/camera_info":CameraInfo,
                  "/d455/points":PointCloud2,"/velodyne_points/points":PointCloud2}
        subs = [n.create_subscription(cls,k,receive(k),sensor) for k,cls in topics.items()]
        try:
            spin(1.5)
            until = time.monotonic()+10
            while time.monotonic()<until:
                spin(.08)
                if not all(k in data for k in topics):
                    continue
                batch = {k:data[k] for k in topics}
                stamps = [Time.from_msg(m.header.stamp).nanoseconds for m in batch.values()]
                if max(stamps)-min(stamps)<=150000000 and abs(read()[2]-min(stamps))<450000000:
                    break
            else:
                raise RuntimeError("No fresh synchronized capture")
            spin(.3)
            out = {}
            for key,m in batch.items():
                name = key.strip("/").replace("/","_")
                stamp = Time.from_msg(m.header.stamp)
                out[name+"_stamp_ns"] = stamp.nanoseconds
                out[name+"_frame"] = m.header.frame_id
                tr = buf.lookup_transform("scan_odom",m.header.frame_id,stamp).transform
                t,q = tr.translation,tr.rotation
                out[name+"_pose"] = [t.x,t.y,t.z,q.x,q.y,q.z,q.w]
                if isinstance(m,Image):
                    out[name] = np.frombuffer(m.data,np.uint8)
                    out[name+"_layout"] = [m.height,m.width,m.step,m.is_bigendian]
                    out[name+"_encoding"] = m.encoding
                elif isinstance(m,CameraInfo):
                    out["K"],out["D"] = np.asarray(m.k),np.asarray(m.d)
                else:
                    xyz = point_cloud2.read_points_numpy(m,field_names=["x","y","z"]).reshape(-1,3)
                    out[name] = xyz[np.isfinite(xyz).all(axis=1)]
                    if len(out[name])<100:
                        raise RuntimeError("Insufficient finite points")
            np.savez_compressed(dest/(label+".npz"),**out)
            print("Captured",label)
        finally:
            for sub in subs:
                n.destroy_subscription(sub)
    try:
        spin(1)
        initial = read()[0]
        anchor = (19.85,16.3,-math.pi/2) if probe else (2.,6.,0.)
        deadline = time.monotonic()+(260 if probe else 2400)
        for label,x,y in (STAIRS if probe else OUT+STAIRS+BACK):
            if label in ("up","down"):
                drive("align_"+label,(x,y),-math.pi/2 if label=="up" else math.pi/2)
            drive(label,(x,y))
            if label.startswith("scan_"):
                drive("aim_"+label,(x,y),math.pi/2+dict(scan_A=-.52,scan_B=-.18,scan_C=.18,scan_D=.52)[label])
                capture(label)
        print("Sequence ended. Verify terrain crossing and target visibility independently.")
    except KeyboardInterrupt:
        events.write(f"Operator stop: {interrupted}\n")
    except Exception as exc:
        events.write(f"Stopped: {exc!r}\n")
        raise
    finally:
        if rclpy.ok():
            stop()
        events.close()
        log.close()
        n.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__=="__main__":
    main()
