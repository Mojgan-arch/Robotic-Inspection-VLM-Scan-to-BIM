"""Bounded stationary rechecks for isolated Gazebo."""
import math
import sys
import time
import numpy as np


def rear_single(scan):
    r = np.asarray(scan.ranges, dtype=float)
    good = np.isfinite(r)&(r>=max(.01,scan.range_min))&(r<=scan.range_max)
    hits = np.flatnonzero(good & (r < .55))
    if good.sum()<100 or len(hits)!=1 or scan.header.frame_id!="velodyne":
        return False
    j = hits[0]
    bearing = math.remainder(scan.angle_min+j*scan.angle_increment, math.tau)
    return r[j]>=.50 and abs(bearing)>=math.radians(155)


def settled(read, spin, initial, clock=time.monotonic):
    end = clock()+1.2
    count = 0
    while clock()<end:
        spin(.04)
        result, stamps = read()
        if any(b<a for a,b in zip(initial,stamps)):
            raise RuntimeError("Sensor clock rollback during recheck")
        if all(b>a for a,b in zip(initial,stamps)):
            initial = stamps
            count += 1
            if count==3 and clock()<end:
                return result
    raise RuntimeError("No three fresh samples during recheck")


def recheck(action, cause, halt, read, spin, stamps):
    halt()
    print("MOTION HOLD", action, cause, file=sys.stderr, flush=True)
    result = settled(read, spin, stamps)
    print("FRESH x3", action, file=sys.stderr, flush=True)
    return result
