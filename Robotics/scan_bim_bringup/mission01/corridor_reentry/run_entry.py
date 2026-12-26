"""Simulation-only route tracker and stationary ROS evidence capture."""
import math
import sys
from pathlib import Path
folder=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(folder/"inspection_resume"))
import resume
import entry
import recovery
import json

class Replan(RuntimeError):
    pass

import os
import signal
import select, sys
import time
from pathlib import Path
import numpy as np
from route import BACK, steer, projected, angle


START = (19.85,18.2,math.pi)
PLAN = [("west_return",1.85,18.2),("merge",1.05,15.2)] + BACK[2:]


def local(initial, xy):
    return projected(initial, START, (*xy,0.))[:2]


def rgb(m):
    order = {"rgb8":[0,1,2],"bgr8":[2,1,0],"rgba8":[0,1,2],"bgra8":[2,1,0]}[m.encoding.lower()]
    channels = 4 if "a" in m.encoding.lower() else 3
    rows = np.frombuffer(m.data,np.uint8).reshape(m.height,m.step)
    return rows[:,:m.width*channels].reshape(m.height,m.width,channels)[:,:,order].copy()


class PathBlocked(RuntimeError):
    """Stop before asking for another decision."""


def main(inspection=False, navigator=None):
    from nav_msgs.msg import Path as Trail
    from geometry_msgs.msg import PoseStamped
    import struct, zlib
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data as sensor
    from rclpy.time import Time
    from nav_msgs.msg import Odometry
    from sensor_msgs.msg import LaserScan, Imu, Image, CameraInfo, PointCloud2
    from sensor_msgs_py import point_cloud2
    from geometry_msgs.msg import Twist
    from tf2_ros import Buffer, TransformListener
    guided = navigator is not None
    if not guided or not inspection:
        raise ValueError("Guided control requires onboard mode")
    mode = "guided" if guided else ("onboard" if inspection else "bypass")
    route = [] if guided else (PLAN[:6] if inspection else PLAN)
    if os.getenv("ROS_DOMAIN_ID")!="71" or os.getenv("GZ_PARTITION")!="pump01_sim":
        raise SystemExit("Use isolated mission launcher")
    root = Path.cwd().parent/"outputs/robotics/unitree_go2"
    pid, launched = (root/"active_m01").read_text().split()
    if launched!=mode or b"go2_slam.launch.py" not in Path("/proc",pid,"cmdline").read_bytes():
        raise SystemExit("Wrong simulator mode or stale launcher")
    if inspection and (os.getenv("ROS_AUTOMATIC_DISCOVERY_RANGE") != "LOCALHOST"
                       or (b"guided.sdf" if guided else b"onboard.sdf") not in Path("/proc",pid,"cmdline").read_bytes()):
        raise SystemExit("Expected isolated tagged simulation")
    if (root/"active_m01").stat().st_mtime > (root/recovery.EP/"onboard.zip").stat().st_mtime:
        raise RuntimeError("New simulator launcher detected")
    dest = recovery.restore(root)
    print("Output",dest)
    rclpy.init(args=[])
    n = rclpy.create_node("mission01",parameter_overrides=[Parameter("use_sim_time",value=True)])
    buf = Buffer()
    listener = TransformListener(buf,n)
    data = {}
    plan = n.create_publisher(Trail,"/pump01_plan",1)
    track = n.create_publisher(Trail,"/pump01_track",1)
    history = []
    def draw(raw):
        if not history or math.dist(raw[:2],history[-1])>.04:
            history.append(raw[:2])
        for pub_path,points in [(plan,[raw[:2] if guided else initial[:2]]+[local(initial,(x,y)) for _,x,y in route]),(track,history)]:
            msg = Trail()
            msg.header.frame_id = "scan_odom"
            msg.header.stamp = n.get_clock().now().to_msg()
            for x,y in points:
                a = PoseStamped()
                a.header = msg.header
                a.pose.position.x,a.pose.position.y = float(x),float(y)
                a.pose.orientation.w = 1.
                msg.poses.append(a)
            pub_path.publish(msg)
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
    def raw_read():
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
    def sample():
        value=raw_read()
        if n.count_publishers(recovery.ODOM)!=1:
            raise RuntimeError("Unexpected odometry publishers")
        msg=data[recovery.ODOM]
        if msg.header.frame_id!="scan_odom" or msg.child_frame_id!="base_link":
            raise RuntimeError("Unexpected odometry frame")
        return (*value,recovery.stamps(data))
    def settle():
        return recovery.stable(sample,spin,lambda:pub.publish(Twist()))
    holds=0
    last_good=None
    def read():
        nonlocal holds,last_good
        try:
            result=sample()[:3]
        except RuntimeError as exc:
            if str(exc)!="Missing or stale /go2_scan_odom" or holds>=3 or last_good is None:
                raise
            stop()
            holds+=1
            print("ODOM HOLD",holds,flush=True)
            print("ODOM HOLD",holds,file=events)
            result=settle()
            a,b=last_good[0],result[0]
            if result[2]<=last_good[2] or math.dist(a[:2],b[:2])>.15 or abs(angle(a[2]-b[2]))>.25:
                raise RuntimeError("Discontinuous odometry after hold")
            print("ODOM RECOVERED",flush=True)
        if last_good and result[2]<last_good[2]:
            raise RuntimeError("Clock reset")
        last_good=result
        return result
    def drive(label,target,face=None):
        if sys.argv[1]!="live":
            raise RuntimeError("Dry mode prohibits motion")
        previous_holds=holds
        terrain = False
        best = math.inf
        updated = last_clock = time.monotonic()
        prior = 0
        printed = 0
        start = projected(anchor,initial,read()[0])
        while True:
            spin(.07)
            raw,tilt,stamp = read()
            if holds!=previous_holds:
                stop()
                raise Replan()
            draw(raw)
            now = time.monotonic()
            if stamp<prior:
                raise RuntimeError("Clock reset")
            if stamp>prior:
                prior,last_clock = stamp,now
            if now-last_clock>.65:
                raise RuntimeError("Clock stopped")
            if now-updated>12:
                raise RuntimeError("No progress")
            if now>deadline:
                raise RuntimeError("Run timeout")
            p = projected(anchor,initial,raw)
            if guided:
                offset = n.corridor.nearest(p[:2])[1]
                events.write(f"{stamp} {label} tilt_rad={tilt:.4f} offset_m={offset:.3f}\n")
                if tilt>.28 or offset>.40:
                    stop()
                    raise RuntimeError(f"Stability stop tilt={tilt:.3f} offset={offset:.3f}")
            if guided and face is not None and math.dist(p[:2],start[:2])>.22:
                raise RuntimeError("Turn drift")
            v,w,done = follow(p,start,target,face)
            if done:
                stop()
                return
            remaining = math.dist(p[:2],target) if face is None else abs(angle(face-p[2]))
            if face is None and remaining>best+.14:
                raise RuntimeError("Retreat in scan odometry")
            if remaining<best-.035:
                updated,best = now,remaining
            if face is None:
                dx,dy = target[0]-start[0],target[1]-start[1]
                err = abs(dx*(p[1]-start[1])-dy*(p[0]-start[0]))/max(.01,math.hypot(dx,dy))
                if err>(.15 if terrain else .25):
                    raise RuntimeError(f"Cross-track error {err:.3f} m at {p}, segment {start} to {target}")
            from inspect_stop import distances, reason
            stats = distances(data["/scan"])
            block = reason(stats,terrain,bool(v))
            events.write(f"{stamp} {label} valid,front,nearest_m,ahead_m={stats} {block}\n")
            if guided and v and not block:
                from navigation.choices import beams, clearance
                radius = clearance(*beams(data["/scan"]),0.)
                if radius<.85:
                    block = "Approach blocked"
            if guided and block=="Approach blocked":
                stop()
                raise PathBlocked(block)
            if block:
                raise RuntimeError(f"{label} {block}, scan={stats}, pose={p}")
            if guided:
                v = min(v,.13)
                w = max(-.18,min(.18,w))
            cmd = Twist()
            cmd.linear.x,cmd.angular.z = float(v),float(w)
            pub.publish(cmd)
            log.write(f"{stamp},{label},{p[0]},{p[1]},{p[2]},{tilt},{v},{w}\n")
            if now-printed>1:
                print(label,"estimated",np.round(p,3),"remaining",round(remaining,3))
                printed=now
    def capture(label):
        graph = dict(n.get_topic_names_and_types())
        images = [k for k,v in graph.items() if "sensor_msgs/msg/Image" in v and "depth" not in k]
        color = next((k for k in ("/d455/image","/d455/color/image_raw","/camera/image_raw","/camera/image") if k in images),None)
        if color is None and len(images)==1:
            color = images[0]
        if inspection and (color != "/d455/image" or "/d455/camera_info" not in graph
                           or n.count_publishers(color) != 1):
            raise RuntimeError("Expected a single onboard D455 source and camera info")
        if not color:
            raise RuntimeError("RGB topic unresolved "+str(images))
        topics = {color:Image,"/d455/points":PointCloud2,"/velodyne_points/points":PointCloud2}
        if color.startswith("/d455/"):
            for k,cls in [("/d455/depth_image",Image),("/d455/camera_info",CameraInfo)]:
                if k in graph:
                    topics[k] = cls
        for k in topics:
            data.pop(k,None)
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
                if inspection and batch[color].header.stamp != batch["/d455/points"].header.stamp:
                    continue
                if max(stamps)-min(stamps)<=150000000 and abs(read()[2]-min(stamps))<450000000:
                    break
            else:
                raise RuntimeError("No fresh synchronized capture")
            until = time.monotonic()+3
            while not all(buf.can_transform("scan_odom",m.header.frame_id,Time.from_msg(m.header.stamp)) for m in batch.values()):
                if time.monotonic()>until:
                    raise RuntimeError("Missing timestamped capture TF")
                spin(.05)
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
            out["rgb_topic"] = color
            if inspection:
                if out["d455_image_frame"] != "d455_camera_link" or out["d455_points_frame"] != out["d455_image_frame"]:
                    raise RuntimeError("Unexpected camera frame")
                out["episode"] = dest.name
                out["station"] = label
            frame = rgb(batch[color])
            if np.ptp(frame)<5:
                raise RuntimeError("Check camera exposure")
            height,width,_ = frame.shape
            def chunk(tag,body):
                return struct.pack(">I",len(body))+tag+body+struct.pack(">I",zlib.crc32(tag+body))
            header = struct.pack(">IIBBBBB",width,height,8,2,0,0,0)
            pixels = b"".join(bytes(1)+row.tobytes() for row in frame)
            (dest/(label+".png")).write_bytes(bytes.fromhex("89504e470d0a1a0a")+
                chunk(b"IHDR",header)+chunk(b"IDAT",zlib.compress(pixels))+chunk(b"IEND",b""))
            np.savez_compressed(dest/(label+".npz"),**out)
            print("Captured",label)
        finally:
            for sub in subs:
                n.destroy_subscription(sub)
    try:
        spin(1)
        from navigation.choices import Guide,beams
        navigator.startup(n,data,spin,raw_read,events)
        raw,_,stamp=settle()
        tr=buf.lookup_transform("base_link","d455_camera_link",Time()).transform
        t,q=tr.translation,tr.rotation
        yaw=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        if abs(q.x)+abs(q.y)>.01:
            raise RuntimeError("Non-planar camera mount")
        print("Mount",t.x,t.y,t.z,yaw,flush=True)
        initial=recovery.anchor(dest,(t.x,t.y,t.z,yaw),START)
        anchor=START
        saved=json.loads((dest/"resume.json").read_bytes())["last"]
        guide=Guide(json.loads((Path(__file__).parent.parent/"inspection_v3_1/memory.json").read_bytes()))
        from navigation.choices import clearance
        from inspect_stop import distances,reason
        topic="/velodyne_points/points"
        sub=n.create_subscription(PointCloud2,topic,receive(topic),sensor)
        try:
            spin(1.)
            settle()
            hold=entry.Hold()
            moving=False
            def observe():
                deadline_hold=time.monotonic()+.45
                while True:
                    result=frame()
                    if time.monotonic()>deadline_hold:
                        raise RuntimeError("Cloud observation timeout")
                    if result is not None:
                        return result
            def frame():
                spin(.055)
                pos,tilt,now,times=sample()
                cloud=data.get(topic)
                scan=data["/scan"]
                if (cloud is None or cloud.header.frame_id!="velodyne" or scan.header.frame_id!="velodyne"
                    or n.count_publishers(topic)!=1 or n.count_publishers("/scan")!=1):
                    raise RuntimeError("Missing or unexpected lidar")
                ct=Time.from_msg(cloud.header.stamp).nanoseconds
                if max(abs(now-t) for t in (*times,ct))>250000000 or abs(ct-times[0])>150000000:
                    raise RuntimeError("Stale re-entry sensors")
                if tilt>.18 or reason(distances(scan),False,True):
                    raise RuntimeError("Tilt or laser guard")
                pts=point_cloud2.read_points_numpy(cloud,field_names=["x","y","z"]).reshape(-1,3)
                try:
                    cloud_clear=hold.check(pts,ct,moving,lambda: pub.publish(Twist()))
                    if cloud_clear is None:
                        if not (dest/"hold_cloud.npz").exists():
                            print("ENTRY HOLD waiting for two clear clouds",flush=True)
                            np.savez(dest/"hold_cloud.npz",xyz=pts,stamp_ns=ct,scan=scan.ranges)
                        return None
                except RuntimeError as fault:
                    pub.publish(Twist())
                    print(str(fault),file=events)
                    np.savez(dest/"blocked_cloud.npz",xyz=pts,stamp_ns=ct,frame=cloud.header.frame_id,
                             scan=scan.ranges,scan_stamp_ns=times[0],angle_min=scan.angle_min,
                             angle_increment=scan.angle_increment,pose=pos,tilt=tilt)
                    raise
                radius=min(cloud_clear,clearance(*beams(scan),0.))
                return projected(START,initial,pos),now,radius
            def forward(speed):
                nonlocal moving
                moving=True
                cmd=Twist()
                cmd.linear.x=speed
                pub.publish(cmd)
            with (dest/"entry.log").open("x",buffering=1) as log_entry:
                entry.execute(guide,saved,observe,forward,stop,sys.argv[1]=="live",log_entry)
        finally:
            stop()
            n.destroy_subscription(sub)
        if sys.argv[1]=="dry":
            return dest
        raw,_,stamp=settle()
        recovery.check_pose(saved,projected(START,initial,raw),stamp,guide)
        beams(data["/scan"])
        print("RESUME READY A preserved",flush=True)
        if guided:
            deadline = time.monotonic()+3600
            navigator(dest,initial,route,draw,read,spin,stop,drive,capture,n,data,receive)
            return dest
    except KeyboardInterrupt:
        events.write(f"Operator stop: {interrupted}\n")
    except Exception as exc:
        if guided:
            stop()
            (dest/"status.json").write_text(json.dumps(dict(state="ABORTED",error=str(exc))))
        events.write(f"Stopped: {exc!r}\n")
        raise
    finally:
        if rclpy.ok():
            stop()
        events.close()
        log.close()
        if inspection and sys.argv[1]=="live":
            from onboard_io import bundle
            bundle(dest)
        n.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


def follow(p,start,target,face=None):
    if face is not None:
        return steer(p,target,False,face)
    dx,dy = target[0]-start[0],target[1]-start[1]
    length = math.hypot(dx,dy)
    if length < .105:
        return steer(p,target)
    ux,uy = dx/length,dy/length
    along = (p[0]-start[0])*ux+(p[1]-start[1])*uy
    ahead = min(length,max(0.,along)+.85)
    point = (start[0]+ahead*ux,start[1]+ahead*uy)
    return steer(p,point)


if __name__=="__main__":
    if sys.argv[1:] not in (["dry"],["live"]):
        raise SystemExit("Use entry.sh dry or live")
    if any("vision" not in resume.api("show",dict(model=m))["capabilities"] for m in (resume.NAV,resume.MODEL)):
        raise SystemExit("Vision model unavailable")
    if sys.argv[1]=="live" and input("Same isolated Gazebo only. Type SIM to re-enter and resume: ")!="SIM":
        raise SystemExit("Cancelled")
    resume.bypass=sys.modules[__name__]
    resume.navigate.startup=resume.startup
    main(inspection=True,navigator=resume.navigate)
