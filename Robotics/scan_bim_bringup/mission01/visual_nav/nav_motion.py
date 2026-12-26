"""Simulation-only diagnostics and turn shaping. No evaluation pose."""
import math
import sys


def sample(odom, imu, pose):
    stamp = odom.header.stamp
    q = imu.orientation
    yaw = math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))
    return stamp.sec*10**9+stamp.nanosec, pose, yaw


def check_delta(old, new, action, w, now):
    t0, a, i0 = old
    t1, b, i1 = new
    ds = math.dist(a[:2], b[:2])
    dy = math.remainder(b[2]-a[2], math.tau)
    di = math.remainder(i1-i0, math.tau)
    info = (f"{action} dt_ms={(t1-t0)/1e6:.1f} age_ms={(now-t1)/1e6:.1f} "
            f"xy_m={ds:.4f} yaw_deg={math.degrees(dy):.2f} "
            f"imu_deg={math.degrees(di):.2f} cmd_rad_s={w:.3f}")
    if t1 < t0 or (t1 == t0 and (ds or dy)):
        raise RuntimeError("Odometry timestamp conflict "+info)
    if ds > .15 or abs(dy) > .22:
        raise RuntimeError("Odometry jump "+info)
    if t1 > t0 and (ds > .08 or abs(dy) > .12 or t1-t0 > 250000000):
        print("ODOM", info, file=sys.stderr, flush=True)


def turn_limit(w, elapsed):
    cap = min(.16, .05+.20*max(0., elapsed))
    return max(-cap, min(cap, w))
