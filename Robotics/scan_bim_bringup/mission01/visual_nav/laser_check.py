"""Laser diagnostics for simulated Go2. Standalone mode only subscribes."""
import math
import time
import numpy as np


class LaserFault(RuntimeError):
    pass


def describe(scan, r, a, good):
    n = int(good.sum())
    close = int(np.count_nonzero(good & (r < .55)))
    flags = (["SPARSE"] if n < 100 else []) + (["NEAR"] if close else [])
    j = np.argmin(np.where(good, r, np.inf)) if n else None
    nearest = f"{r[j]:.4f}m angle_deg={math.degrees(a[j]):.1f}" if n else "none"
    return (f"LASER {'+'.join(flags) or 'OK'} frame={getattr(getattr(scan,'header',None),'frame_id','unknown')} "
            f"valid={n}/{len(r)} under_55cm={close} nearest={nearest}")


def main():
    import rclpy
    from sensor_msgs.msg import LaserScan
    from rclpy.qos import qos_profile_sensor_data
    from guard import scan_state, options, LaserFault as guard_fault
    rclpy.init()
    node = rclpy.create_node("visual_scan_check")
    results = []
    def read(scan):
        r = np.asarray(scan.ranges, dtype=float)
        a = scan.angle_min + scan.angle_increment*np.arange(len(r))
        good = np.isfinite(r)&(r>=max(.01,scan.range_min))&(r<=scan.range_max)
        try:
            allowed = options(scan_state(scan))
        except guard_fault:
            allowed = []
        results.append((scan.header.stamp.sec, scan.header.stamp.nanosec, bool(allowed)))
        print(describe(scan,r,a,good), "allowed", allowed, flush=True)
    node.create_subscription(LaserScan, "/scan", read, qos_profile_sensor_data)
    deadline = time.monotonic()+10
    try:
        while len(results)<20 and time.monotonic()<deadline:
            rclpy.spin_once(node, timeout_sec=.1)
    finally:
        node.destroy_node()
        rclpy.shutdown()
    ok = len(results)==20 and all(x[2] for x in results)
    ok = ok and all(x[:2]<y[:2] for x,y in zip(results,results[1:]))
    print("SCAN PASS" if ok else "SCAN STOP", len(results))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

def restrict(context):
    context["allowed"]=[a for a in context["allowed"] if a!="FORWARD"]
    context["mode"]+=". Previous forward interrupted by lidar. Reassess, no forward."
