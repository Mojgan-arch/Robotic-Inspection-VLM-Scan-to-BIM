"""Planar scan registration and a separate odometry parent for simulated Go2."""
import math
import numpy as np


def rot(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s], [s, c]])


def yaw(q):
    return math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))


def project(ranges, angle, step, pose):
    r = np.asarray(ranges, dtype=float)
    a = angle + np.arange(len(r))*step + pose[2]
    ok = np.isfinite(r) & (r >= .55) & (r < 16.)
    return np.column_stack((np.cos(a[ok]), np.sin(a[ok]))) * r[ok,None] + pose[:2]


def match(ref, cur, initial):
    """Align current points to reference via trimmed point-to-line residuals."""
    if min(len(ref), len(cur)) < 60:
        return None
    d = ref[2:] - ref[:-2]
    lengths = np.linalg.norm(d, axis=1)
    good = (lengths > .008) & (lengths < .55)
    good &= np.maximum(np.linalg.norm(ref[1:-1]-ref[2:],axis=1),
                       np.linalg.norm(ref[1:-1]-ref[:-2],axis=1)) < .32
    target = ref[1:-1][good]
    normal = d[good][:,::-1] * [-1,1] / lengths[good,None]
    if len(target)<45:
        return None
    pose = np.array(initial, dtype=float)
    for _ in range(10):
        p = cur @ rot(pose[2]).T
        x = p + pose[:2]
        dist = (x[:,0,None]-target[:,0])**2 + (x[:,1,None]-target[:,1])**2
        idx = dist.argmin(axis=1)
        n = normal[idx]
        error = ((x-target[idx])*n).sum(axis=1)
        keep = (dist.min(axis=1)<.25**2) & (np.abs(error)<.14)
        if keep.sum()<max(40, len(cur)*.35):
            return None
        A = np.column_stack((n, p[:,0]*n[:,1]-p[:,1]*n[:,0]))[keep]
        e = error[keep]
        w = np.sqrt(.025/np.maximum(np.abs(e),.025))
        delta, _, rank, sv = np.linalg.lstsq(A*w[:,None], -e*w, rcond=None)
        if rank<3 or sv[-1]<.015*sv[0]:
            return None
        pose += delta
        if np.linalg.norm(delta)<.0002:
            break
    if np.median(np.abs(e))>.045 or np.linalg.norm(delta)>.012:
        return None
    return pose


def main():
    import rclpy
    from rclpy.time import Time
    from rclpy.qos import qos_profile_sensor_data
    from tf2_ros import Buffer, TransformListener, TransformBroadcaster, TransformException
    from sensor_msgs.msg import LaserScan
    from nav_msgs.msg import Odometry
    from geometry_msgs.msg import TransformStamped
    rclpy.init()
    node = rclpy.create_node("go2_scan_odom")
    buf = Buffer()
    listener = TransformListener(buf, node)
    broadcaster = TransformBroadcaster(node)
    pub = node.create_publisher(Odometry, "/go2_scan_odom", 10)
    from collections import deque
    latest = deque(maxlen=10)
    node.create_subscription(LaserScan, "/scan", lambda msg: latest.append(msg), qos_profile_sensor_data)
    ref = previous = origin = None
    correction = np.zeros(3)
    last = logged = -1.
    while rclpy.ok():
        rclpy.spin_once(node, timeout_sec=.03)
        if not latest:
            continue
        scan = latest[0]
        stamp = Time.from_msg(scan.header.stamp)
        t = stamp.nanoseconds*1.e-9
        if t-last<.065 or scan.header.frame_id!="velodyne" or node.get_clock().now().nanoseconds-stamp.nanoseconds>500000000:
            latest.popleft()
            continue
        try:
            def at(frame):
                tr = buf.lookup_transform("odom",frame,stamp).transform
                return np.array([tr.translation.x,tr.translation.y,yaw(tr.rotation)])
            laser, base = at("velodyne"), at("base_link")
        except TransformException:
            continue
        latest.popleft()
        points = project(scan.ranges,scan.angle_min,scan.angle_increment,laser)
        if len(points)<60:
            continue
        if ref is None:
            ref, origin, anchor = points, base.copy(), base.copy()
        fit = match(ref,points,correction)
        if fit is None:
            if t-logged>1:
                print("Scan registration rejected; no update",flush=True)
                logged=t
            continue
        pos = rot(fit[2]) @ base[:2] + fit[:2]
        heading = fit[2]+base[2]
        velocity = np.zeros(2)
        omega = 0.
        if previous is not None:
            diff = pos-previous[:2]
            turn = math.remainder(heading-previous[2],2*math.pi)
            if np.linalg.norm(diff)>.04+.40*min(.3,t-last) or abs(turn)>.08+.8*min(.3,t-last):
                continue
            velocity = rot(-heading) @ diff / (t-last)
            omega = turn/(t-last)
        previous = np.r_[pos,heading]
        correction, last = fit,t
        if np.linalg.norm(pos-anchor[:2])>.18 or abs(math.remainder(heading-anchor[2],2*math.pi))>.18:
            ref = points @ rot(fit[2]).T + fit[:2]
            anchor = previous.copy()
        tf = TransformStamped()
        tf.header.stamp = scan.header.stamp
        tf.header.frame_id, tf.child_frame_id = "scan_odom","odom"
        tf.transform.translation.x,tf.transform.translation.y = map(float,fit[:2])
        tf.transform.rotation.z,tf.transform.rotation.w = math.sin(fit[2]/2),math.cos(fit[2]/2)
        broadcaster.sendTransform(tf)
        msg = Odometry()
        msg.header, msg.child_frame_id = tf.header,"base_link"
        msg.pose.pose.position.x,msg.pose.pose.position.y = map(float,pos)
        msg.pose.pose.orientation.z,msg.pose.pose.orientation.w = math.sin(heading/2),math.cos(heading/2)
        msg.twist.twist.linear.x,msg.twist.twist.linear.y = map(float,velocity)
        msg.twist.twist.angular.z = omega
        pub.publish(msg)
        if t-logged>=1:
            print("raw TF %.4f m | scan %.4f m | points %d" %
                  (np.linalg.norm(base[:2]-origin[:2]),np.linalg.norm(pos-origin[:2]),len(points)),flush=True)
            logged=t


if __name__=="__main__":
    main()

