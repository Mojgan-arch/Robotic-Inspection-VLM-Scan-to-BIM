"""Bounded Gazebo-only exploration using Nav2 FollowPath."""
import math
import sys
import signal
import time
from pathlib import Path
import numpy as np
import rclpy
from rclpy.action import ActionClient
from rclpy.qos import qos_profile_sensor_data as sensor, QoSProfile, DurabilityPolicy
from rclpy.time import Time
from rclpy.parameter import Parameter
from tf2_ros import Buffer, TransformListener
from tf2_msgs.msg import TFMessage
from nav2_msgs.action import FollowPath
from nav_msgs.msg import OccupancyGrid, Odometry
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist, PoseStamped
from explore_grid import plan, observed

now = time.monotonic


def yaw(q):
    return math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))


def save(m):
    folder = Path.cwd().parent / "outputs/slam" / time.strftime("run_%Y%m%d_%H%M%S")
    folder.mkdir(parents=True, exist_ok=False)
    a = m.info
    np.savez_compressed(folder/"grid.npz", data=np.asarray(m.data).reshape(a.height,a.width),
                        resolution=a.resolution, origin=[a.origin.position.x,a.origin.position.y])
    grid = np.asarray(m.data).reshape(a.height,a.width)
    gray = np.where(grid==0,254,np.where(grid>=65,0,205)).astype("uint8")
    (folder/"map.pgm").write_bytes(f"P5\n{a.width} {a.height}\n255\n".encode()+gray[::-1].tobytes())
    origin = [a.origin.position.x,a.origin.position.y,yaw(a.origin.orientation)]
    (folder/"map.yaml").write_text(f"image: map.pgm\nmode: trinary\nresolution: {a.resolution}\n"
        f"origin: {origin}\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n")
    print("Grid snapshot:", folder)


def main():
    run = "--one-goal-sim" in sys.argv
    rclpy.init(args=[])
    def interrupt(*args):
        raise KeyboardInterrupt
    signal.signal(signal.SIGINT,interrupt)
    n = rclpy.create_node("go2_explorer", parameter_overrides=[Parameter("use_sim_time", value=True)])
    buf = Buffer()
    listener = TransformListener(buf, n)
    client = ActionClient(n, FollowPath, "/follow_path")
    data, times, channels = {}, {}, set()
    def store(key):
        def receive(msg):
            data[key], times[key] = msg, now()
        return receive
    def track(channel):
        def receive(msg):
            for t in msg.transforms:
                if (t.header.frame_id,t.child_frame_id)==("map","scan_odom"):
                    channels.add(channel)
                    times[channel] = now()
        return receive
    static = QoSProfile(depth=100, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    n.create_subscription(TFMessage,"/tf_static",track("static"),static)
    n.create_subscription(TFMessage,"/tf",track("dynamic"),sensor)
    for cls, topic in [(LaserScan,"/scan"),(Odometry,"/go2_scan_odom"),(Twist,"/go2_nav_raw")]:
        n.create_subscription(cls,topic,store(topic),sensor)
    n.create_subscription(OccupancyGrid,"/map",store("/map"),static)
    for source in ("/odom", "/odom/raw", "/odom/local"):
        n.create_subscription(Odometry,source,store(source),sensor)
    def spin(seconds):
        end = now()+seconds
        while now()<end:
            rclpy.spin_once(n,timeout_sec=.02)
    def transform(frame):
        return buf.lookup_transform("map",frame,Time()).transform
    def ready():
        if channels!={"dynamic"} or any(now()-times.get(k,-100)>limit for k,limit in
                [("/scan",.8),("/go2_scan_odom",.8),("dynamic",1.),("/map",10.)]):
            raise RuntimeError("Missing or stale scan, odom, map or TF: "+str((list(data),channels)))
        scan = data["/scan"]
        ranges = np.asarray(scan.ranges)
        valid = ranges[np.isfinite(ranges) & (ranges>0)]
        if len(valid)<100 or min(valid)<.72:
            raise RuntimeError("Sparse scan or close return")
        if scan.header.frame_id!="velodyne" or not buf.can_transform("map","base_link",Time()):
            raise RuntimeError("Check frames")
        stamp = n.get_clock().now().nanoseconds
        if not stamp or abs(stamp-Time.from_msg(scan.header.stamp).nanoseconds)>800000000:
            raise RuntimeError("Check simulation clock")
        if abs(stamp-Time.from_msg(data["/go2_scan_odom"].header.stamp).nanoseconds)>600000000:
            raise RuntimeError("Stale scan odometry")
        if run:
            if {e.node_name for e in n.get_publishers_info_by_topic("/go2_nav_raw")} != {"controller_server"}:
                raise RuntimeError("Check controller_server output remap")
            subs = {e.node_name for e in n.get_subscriptions_info_by_topic("/cmd_vel")}
            if subs!={"gazebo_bridge","quadruped_controller_node"} or n.count_publishers("/cmd_vel")!=1:
                raise RuntimeError("Unexpected /cmd_vel endpoints: "+str(subs))
    pub = None
    handle = None
    visits = []
    deadline = now()+900
    try:
        spin(5)
        if run:
            if n.count_publishers("/cmd_vel") or not client.wait_for_server(timeout_sec=5):
                raise RuntimeError("Check /cmd_vel or Nav2 FollowPath server")
            pub = n.create_publisher(Twist,"/cmd_vel",1)
            spin(.6)
        for step in range(1):
            if now()>deadline:
                break
            ready()
            m, scan = data["/map"],data["/scan"]
            a = m.info
            if m.header.frame_id!="map" or abs(yaw(a.origin.orientation))>1e-6:
                raise RuntimeError("Expected axis-aligned map")
            g = np.asarray(m.data).reshape(a.height,a.width)
            s, o = a.resolution,a.origin.position
            def cell(x,y):
                return ((y-o.y)/s,(x-o.x)/s)
            robot, laser = transform("base_link"),transform("velodyne")
            p,t = robot.translation,laser.translation
            start = tuple(map(math.floor,cell(p.x,p.y)))
            angles = scan.angle_min+np.arange(len(scan.ranges))*scan.angle_increment+yaw(laser.rotation)
            evidence = observed(g.shape,cell(t.x,t.y),angles,np.asarray(scan.ranges),s,g)
            path,count,gaps = plan(g,start,s,evidence,[cell(*v) for v in visits[-30:]],yaw(robot.rotation))
            print("Step",step,"known",int((g>=0).sum()),"ray gaps",gaps,"reachable",count,"path cells",len(path),flush=True)
            if path:
                y1,x1 = path[-1]
                bearing = math.atan2(o.y+(y1+.5)*s-p.y,o.x+(x1+.5)*s-p.x)
                print("Goal bearing relative (deg):",round(math.degrees(math.remainder(bearing-yaw(robot.rotation),2*math.pi)),1))
            if not path or not run:
                print("No further goal or preview only. Coverage not certified.")
                break
            goal = FollowPath.Goal()
            if hasattr(goal, "progress_checker_id"):
                goal.progress_checker_id = "progress_checker"
            goal.controller_id = "FollowPath"
            goal.goal_checker_id = "goal_checker"
            goal.path.header.frame_id = "map"
            goal.path.header.stamp = n.get_clock().now().to_msg()
            for k,(i,j) in enumerate(path):
                pose = PoseStamped()
                pose.header = goal.path.header
                pose.pose.position.x = o.x+(j+.5)*s
                pose.pose.position.y = o.y+(i+.5)*s
                i0,j0 = path[max(0,k-1)]
                i1,j1 = path[min(len(path)-1,k+1)]
                angle = math.atan2(i1-i0,j1-j0)
                pose.pose.orientation.z = math.sin(angle/2)
                pose.pose.orientation.w = math.cos(angle/2)
                goal.path.poses.append(pose)
            visits.append((p.x,p.y))
            future = client.send_goal_async(goal)
            wait_until = now()+4
            while not future.done() and now()<wait_until:
                spin(.03)
            handle = future.result()
            if not handle or not handle.accepted:
                raise RuntimeError("FollowPath rejected")
            result = handle.get_result_async()
            start_time = now()
            last_log = 0.
            def odom_pose():
                tr = buf.lookup_transform("scan_odom","base_link",Time()).transform
                return tr.translation.x,tr.translation.y,yaw(tr.rotation)
            x0,y0,h0 = odom_pose()
            def original():
                p = buf.lookup_transform("odom","base_link",Time()).transform.translation
                return complex(p.x,p.y)
            baseline = original()
            def metrics():
                return {k: complex(v.pose.pose.position.x,v.pose.pose.position.y)
                        for k,v in data.items() if isinstance(v,Odometry)}
            topics_start = metrics()
            while not result.done():
                spin(.05)
                ready()
                if now()>min(deadline,start_time+12):
                    print("12 s trial limit. Cancelling.")
                    break
                cmd = Twist()
                if not result.done() and times.get("/go2_nav_raw",0)>max(start_time,now()-.3):
                    raw = data["/go2_nav_raw"]
                    if not all(map(math.isfinite,(raw.linear.x,raw.angular.z))):
                        raise RuntimeError("Invalid command")
                    cmd.linear.x = min(.12,max(0.,raw.linear.x))
                    cmd.angular.z = min(.30,max(-.30,raw.angular.z))
                if now()-last_log >= .5:
                    last_log = now()
                    x,y,h = odom_pose()
                    raw = data.get("/go2_nav_raw",Twist())
                    print("original_m %.4f t %.1f raw(v,w) %.3f %.3f sent %.3f %.3f scan_m %.3f yaw_deg %.1f" %
                          (abs(original()-baseline),last_log-start_time,raw.linear.x,raw.angular.z,cmd.linear.x,cmd.angular.z,
                           math.hypot(x-x0,y-y0),math.degrees(math.remainder(h-h0,2*math.pi))),flush=True)
                pub.publish(cmd)
            if not result.done():
                break
            pub.publish(Twist())
            handle = None
            print("Action status:",result.result().status)
            if result.result().status!=4:
                raise RuntimeError("FollowPath ended: "+str(result.result().result))
            spin(3)
    except KeyboardInterrupt:
        print("Operator stop")
    finally:
        if "topics_start" in locals():
            print("Topic deltas (m):", {k:round(abs(v-topics_start[k]),5)
                  for k,v in metrics().items() if k in topics_start})
        if pub and rclpy.ok():
            if handle:
                handle.cancel_goal_async()
            for _ in range(6):
                pub.publish(Twist())
                spin(.05)
        if run and "/map" in data:
            save(data["/map"])
        n.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__=="__main__":
    main()
