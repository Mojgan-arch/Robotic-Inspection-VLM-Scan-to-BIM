"""Single simulated approach and ascent attempt from a fresh flat launch."""
from flat_check import OUT, tilt_of
from route import projected, steer, STAIRS
from inspect_stop import distances, reason
from pathlib import Path
import math, os, signal, sys, time


def control(initial, current):
    pose = projected((19.85,17.1,-math.pi/2), initial, current)
    if abs(pose[0]-19.85)>.24 or abs(math.remainder(pose[2]+math.pi/2,2*math.pi))>.45:
        raise RuntimeError("Outside approach corridor")
    return pose, steer(pose, STAIRS[1][1:], True)


class Hold:
    def __init__(self):
        self.start = None
        self.last = self.count = self.events = 0

    def wait(self, block, stamp, now):
        if block and block != "Approach blocked":
            raise RuntimeError(block)
        if self.start is None:
            if not block:
                return False
            self.start = now
            self.events += 1
        if self.events > 2 or now-self.start >= 3:
            raise RuntimeError("Repeated or persistent approach block")
        if block:
            self.count = 0
        elif stamp > self.last:
            self.count += 1
        self.last = max(self.last, stamp)
        if self.count >= 5:
            self.start = None
            self.count = 0
            return False
        return True


def run():
    from nav_msgs.msg import Path as Track
    from geometry_msgs.msg import PoseStamped
    import rclpy
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data as qos
    from rclpy.time import Time
    from sensor_msgs.msg import Imu, LaserScan
    from nav_msgs.msg import Odometry
    from geometry_msgs.msg import Twist
    pid, mode = (OUT/"active_m01").read_text().split()
    if mode!="flat" or b"baseline.launch.py" not in Path("/proc",pid,"cmdline").read_bytes():
        raise SystemExit("Restart using flat_check.py start")
    rclpy.init(args=[])
    n = rclpy.create_node("flat_check",parameter_overrides=[Parameter("use_sim_time",value=True)])
    data = {}
    peak = 0.
    def imu(m):
        nonlocal peak
        peak = max(peak,tilt_of(m.orientation))
        data["imu"] = m
    n.create_subscription(Imu,"/imu/data",imu,qos)
    n.create_subscription(LaserScan,"/scan",lambda m:data.update(scan=m),qos)
    n.create_subscription(Odometry,"/go2_scan_odom",lambda m:data.update(odom=m),qos)
    def spin(dt):
        end = time.monotonic()+dt
        while time.monotonic()<end:
            rclpy.spin_once(n,timeout_sec=.01)
    gate = Hold()
    def check(moving=False):
        t = n.get_clock().now().nanoseconds
        for key in ("scan","imu","odom"):
            if key not in data or not t or abs(t-Time.from_msg(data[key].header.stamp).nanoseconds)>600000000:
                if key=="odom":
                    gate.count = 0
                    return None
                raise RuntimeError("Missing or stale "+key)
        if peak>.48:
            raise RuntimeError(f"Tilt exceeded: {math.degrees(peak):.2f} deg")
        block = reason(distances(data["scan"]),True,True)
        if block and not moving:
            raise RuntimeError(block)
        if moving and (block or gate.start is not None):
            pub.publish(Twist())
            scan = data["scan"]
            ns = Time.from_msg(scan.header.stamp).nanoseconds
            if block and gate.start is None:
                import json
                path = OUT/f"blocked_{pid}_{ns}.json"
                with path.open("x") as f:
                    json.dump(dict(stamp_ns=ns,frame=scan.header.frame_id,
                        angle_min=scan.angle_min,angle_increment=scan.angle_increment,
                        ranges=[r if math.isfinite(r) else None for r in scan.ranges]),f)
                print("STOP scan",path,"stats",distances(scan))
            if gate.wait(block,ns,time.monotonic()):
                return False
            print("Five clear scans. Rechecking pose.")
        names = sorted(e.node_name for e in n.get_subscriptions_info_by_topic("/cmd_vel"))
        if names!=["gazebo_bridge","quadruped_controller_node"] or n.count_publishers("/cmd_vel")!=1:
            raise RuntimeError("Check velocity endpoints "+str(names))
        p = data["odom"].pose.pose.position
        if not math.isfinite(p.x+p.y):
            raise RuntimeError("Invalid pose")
        q = data["odom"].pose.pose.orientation
        yaw = 2*math.atan2(q.z,q.w)
        if not math.isfinite(yaw):
            raise RuntimeError("Invalid heading")
        return (p.x,p.y,yaw)
    spin(3)
    if n.count_publishers("/cmd_vel"):
        raise SystemExit("Another velocity publisher")
    pub = n.create_publisher(Twist,"/cmd_vel",1)
    def interrupt(*args):
        raise KeyboardInterrupt
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
        signal.signal(sig,interrupt)
    spin(1)
    initial = check()
    if peak>.10:
        raise SystemExit("Unstable at rest")

    if initial is None:
        raise SystemExit("Wait for stable scan odometry")
    plan = n.create_publisher(Track,"/stairs_plan",1)
    trail = n.create_publisher(Track,"/stairs_track",1)
    def draw(pub, points):
        msg = Track()
        msg.header.frame_id = "scan_odom"
        msg.header.stamp = n.get_clock().now().to_msg()
        for x,y in points:
            point = PoseStamped()
            point.header = msg.header
            point.pose.position.x,point.pose.position.y = float(x),float(y)
            point.pose.orientation.w = 1.
            msg.poses.append(point)
        pub.publish(msg)
    x,y,a = initial
    line = [(x,y),(x+4.25*math.cos(a),y+4.25*math.sin(a))]
    import select
    print("Check green route in RViz. Press Enter here to start.")
    while not select.select([sys.stdin],[],[],0)[0]:
        draw(plan,line)
        spin(.2)
    if sys.stdin.readline()!="\n" or peak>.1:
        raise SystemExit("Cancelled or unstable")
    history = [(x,y)]
    with (OUT/f"flat_trial_{pid}.csv").open("x",buffering=1) as log:
        log.write("elapsed,x,y,peak_deg,v,w\n")
        start = progress = time.monotonic()
        best = 0.
        missing = None
        stamp = n.get_clock().now().nanoseconds
        try:
            while time.monotonic()-start<120:
                now = time.monotonic()
                raw = check(True)
                if raw is False:
                    spin(.05)
                    continue
                if raw is None:
                    pub.publish(Twist())
                    if missing is None:
                        print("HOLD odometry")
                        missing = now
                    if now-missing>5:
                        raise RuntimeError("No odometry recovery")
                    spin(.05)
                    continue
                missing = None
                tick = n.get_clock().now().nanoseconds
                if tick<=stamp:
                    pub.publish(Twist())
                    spin(.05)
                    continue
                stamp = tick
                if math.dist(raw[:2],history[-1])>.16:
                    raise RuntimeError("Pose jump")
                pose,(v,w,done) = control(initial,raw)
                history.append(raw[:2])
                if len(history)%5==0:
                    draw(plan,line)
                    draw(trail,history[::3])
                distance = 17.1-pose[1]
                if distance>best+.06:
                    best,progress = distance,now
                    print("Estimated forward m:",round(best,3))
                if done:
                    print("Planar target estimated. Verify height separately.")
                    break
                if now-progress>10:
                    raise RuntimeError("No forward progress")
                cmd = Twist()
                cmd.linear.x,cmd.angular.z = float(v),float(w)
                log.write(f"{now-start},{pose[0]},{pose[1]},{math.degrees(peak)},{v},{w}\n")
                pub.publish(cmd)
                spin(.05)
            else:
                print("Time limit")
        finally:
            for _ in range(8):
                pub.publish(Twist())
                spin(.05)
            print("STOP. Peak tilt deg:",round(math.degrees(peak),2))
    n.destroy_node()
    rclpy.shutdown()


if __name__=="__main__":
    os.environ.update(ROS_DOMAIN_ID="71",ROS_AUTOMATIC_DISCOVERY_RANGE="LOCALHOST",GZ_PARTITION="pump01_sim")
    run()
