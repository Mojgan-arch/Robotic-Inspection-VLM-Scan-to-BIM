"""Ubuntu Gazebo only. Requests one image decision at a time over SSH stdio."""
import base64,json,math,os,signal,sys,time,select,struct,zlib
from pathlib import Path
import numpy as np
from guard import accept,command,scan_state,options,wrap

def png(m):
    if (m.encoding,m.width,m.height,m.step)!=("rgb8",640,480,1920):
        raise ValueError("Check D455 RGB layout")
    rows=np.frombuffer(m.data,np.uint8).reshape(480,1920)
    if np.ptp(rows)<5:
        raise ValueError("Blank image")
    def chunk(tag,body):
        return struct.pack(">I",len(body))+tag+body+struct.pack(">I",zlib.crc32(tag+body))
    pixels=b"".join(bytes(1)+row.tobytes() for row in rows)
    return bytes.fromhex("89504e470d0a1a0a")+chunk(b"IHDR",struct.pack(">IIBBBBB",640,480,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(pixels))+chunk(b"IEND",b"")

def launch_check():
    for k,v in dict(ROS_DOMAIN_ID="71",ROS_AUTOMATIC_DISCOVERY_RANGE="LOCALHOST",GZ_PARTITION="pump01_sim").items():
        if os.getenv(k)!=v:
            raise RuntimeError("Incorrect simulation environment")
    pid,mode=(Path("../outputs/robotics/unitree_go2/active_m01")).read_text().split()
    if mode!="bypass" or b"go2_slam.launch.py" not in Path("/proc",pid,"cmdline").read_bytes():
        raise RuntimeError("Start fresh stock Go2 with bypass.sh start")

def main(live):
    launch_check()
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import LaserScan,Image,Imu
    from nav_msgs.msg import Odometry
    from geometry_msgs.msg import Twist
    rclpy.init(args=[])
    n=rclpy.create_node("visual_pilot",parameter_overrides=[Parameter("use_sim_time",value=True)])
    data={}
    for name,cls in [("/scan",LaserScan),("/imu/data",Imu),("/go2_scan_odom",Odometry),("/d455/image",Image)]:
        n.create_subscription(cls,name,lambda m,k=name:data.update({k:(m,time.monotonic())}),qos_profile_sensor_data)
    def spin(t):
        end=time.monotonic()+t
        while time.monotonic()<end:
            rclpy.spin_once(n,timeout_sec=.01)
    spin(3)
    if n.count_publishers("/cmd_vel"):
        raise RuntimeError("Other velocity source")
    pub=n.create_publisher(Twist,"/cmd_vel",1) if live else None
    def halt():
        if pub and rclpy.ok():
            for _ in range(5):
                pub.publish(Twist())
                time.sleep(.025)
    from nav_sync import Skew, synchronized
    def snapshot():
        launch_check()
        nodes=sorted(e.node_name for e in n.get_subscriptions_info_by_topic("/cmd_vel"))
        if nodes!=["gazebo_bridge","quadruped_controller_node"] or n.count_publishers("/cmd_vel")!=int(live):
            raise RuntimeError("Unexpected velocity graph "+str(nodes))
        now=n.get_clock().now().nanoseconds
        stamps={}
        for k in ("/scan","/imu/data","/go2_scan_odom","/d455/image"):
            if k not in data:
                raise RuntimeError("Missing "+k)
            msg,arrived=data[k]
            stamp=msg.header.stamp
            stamps[k]=stamp.sec*10**9+stamp.nanosec
            if not now or abs(now-stamps[k])>550000000 or time.monotonic()-arrived>.65:
                raise RuntimeError("Stale "+k)
        q=data["/imu/data"][0].orientation
        if not .95<sum(t*t for t in (q.x,q.y,q.z,q.w))<1.05 or 1-2*(q.x*q.x+q.y*q.y)<math.cos(.38):
            raise RuntimeError("IMU guard")
        p=data["/go2_scan_odom"][0].pose.pose
        pose=(p.position.x,p.position.y,2*math.atan2(p.orientation.z,p.orientation.w))
        if not np.isfinite(pose).all():
            raise RuntimeError("Invalid pose")
        ranges=scan_state(data["/scan"][0])
        if max(stamps.values())-min(stamps.values())>350000000:
            raise Skew(now,stamps)
        return pose,ranges,now
    def state():
        return synchronized(snapshot,halt,spin)
    def interrupt(*args):
        raise KeyboardInterrupt
    for sig in (signal.SIGHUP,signal.SIGTERM,signal.SIGINT):
        signal.signal(sig,interrupt)
    history=[]
    from laser_check import LaserFault, restrict
    interrupted=False
    from nav_hold import rear_single, recheck
    def stamps():
        return tuple(m.header.stamp.sec*10**9+m.header.stamp.nanosec
                     for m in (data["/scan"][0],data["/go2_scan_odom"][0]))
    def read_checked():
        return state(), stamps()
    try:
        for i in range(60):
            halt()
            spin(1.3)
            start,ranges,stamp=state()
            image=png(data["/d455/image"][0])
            context=dict(allowed=options(ranges),lidar_m=ranges,history=history[-6:],
                         mode="stationary decision, turns 35 degrees, forward up to 1.4 metres")
            if interrupted:
                restrict(context)
            print("FRAME "+json.dumps(dict(seq=i,image=base64.b64encode(image).decode(),context=context)),flush=True)
            until=time.monotonic()+260
            while not select.select([sys.stdin],[],[],0)[0]:
                spin(.08)
                if time.monotonic()>until:
                    raise RuntimeError("Decision timeout")
            reply=json.loads(sys.stdin.readline())
            if reply["seq"]!=i:
                raise RuntimeError("Wrong decision number")
            spin(.15)
            p,r,t=state()
            if time.monotonic()>until:
                raise RuntimeError("Late decision")
            if t<=stamp or math.dist(p[:2],start[:2])>.09 or abs(wrap(p[2]-start[2]))>.10:
                raise RuntimeError("Pose or clock changed during inference")
            allowed=set(options(r))&set(context["allowed"])
            action=accept(reply["answer"],allowed,history[-1] if history else None)
            print("STATUS",i,action,flush=True)
            if not live or action in ("STOP","CANDIDATE"):
                return
            history.append(action)
            if action=="HOLD":
                continue
            if len(history)>=6 and all(a in ("LEFT","RIGHT") for a in history[-6:]):
                raise RuntimeError("Search not progressing")
            step=min(1.4,r["ahead"]-1.08)
            if action=="FORWARD" and step<.14:
                return
            start=p
            previous=t
            from nav_motion import sample, check_delta, turn_limit
            def measured():
                return sample(data["/go2_scan_odom"][0], data["/imu/data"][0], p)
            recent=measured()
            motion_start=t
            last_w=0.
            last=time.monotonic()
            deadline=last+25
            best=math.inf
            progress=last
            holds=0
            while True:
                spin(.055)
                if select.select([sys.stdin],[],[],0)[0]:
                    raise RuntimeError("Link lost or interrupted")
                try:
                    p,r,t=state()
                except LaserFault as fault:
                    halt()
                    if action!="FORWARD" or interrupted:
                        raise
                    if holds<2 and rear_single(data["/scan"][0]):
                        holds+=1
                        p,r,t=recheck(action,fault,halt,read_checked,spin,stamps())
                    else:
                        print("CANCEL FORWARD",fault,file=sys.stderr,flush=True)
                        interrupted=True
                        break
                drift=math.dist(start[:2],p[:2])
                if action in ("LEFT","RIGHT") and drift>.22:
                    cause=f"Turn drift xy_m={drift:.4f} start={start} current={p}"
                    if holds:
                        raise RuntimeError(cause)
                    holds+=1
                    p,r,t=recheck(action,cause,halt,read_checked,spin,stamps())
                    drift=math.dist(start[:2],p[:2])
                    if drift>.22:
                        raise RuntimeError(f"Turn drift persists xy_m={drift:.4f} pose={p}")
                if select.select([sys.stdin],[],[],0)[0]:
                    raise RuntimeError("Link lost or interrupted")
                now=time.monotonic()
                current=measured()
                check_delta(recent,current,action,last_w,t)
                recent=current
                if t<previous or now>deadline or now-progress>5:
                    raise RuntimeError("Clock, motion timeout or stalled")
                if t>previous:
                    last,previous=now,t
                if now-last>.35:
                    raise RuntimeError("Paused simulator")
                if action=="FORWARD" and action not in options(r):
                    break
                v,w,left=command(action,start,p,r,step)
                if left<.06:
                    interrupted=False
                    break
                if left<best-.03:
                    progress,best=now,left
                if action in ("LEFT","RIGHT"):
                    w=turn_limit(w,(t-motion_start)*1e-9)
                last_w=w
                msg=Twist()
                msg.linear.x,msg.angular.z=v,w
                pub.publish(msg)
            halt()
        print("STATUS step budget exhausted",flush=True)
    finally:
        halt()
        n.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__=="__main__":
    main(sys.argv[1:]==["--gazebo"])

