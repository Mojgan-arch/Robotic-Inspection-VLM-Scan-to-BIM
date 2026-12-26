"""Stationary-only diagnostic. No velocity output."""
import math
import time
import numpy as np


def profile(x, y, z):
    r = np.hypot(x, y)
    angle = np.arctan2(y, x)
    valid = np.isfinite(r) & np.isfinite(z) & (abs(angle)<.65) & (r>=.45) & (r<1.5)
    near = valid & (r<.55) & (z>=-.12) & (z<=.25)
    return np.column_stack((r[near], np.degrees(angle[near]), z[near])), np.column_stack((x[valid],y[valid],z[valid]))


def main():
    import rclpy
    from rclpy.qos import qos_profile_sensor_data as qos
    from sensor_msgs.msg import PointCloud2, LaserScan
    from sensor_msgs_py.point_cloud2 import read_points_numpy
    from inspect_stop import distances, reason
    from collections import Counter
    rclpy.init()
    n = rclpy.create_node("stationary_step_profile")
    clouds, scans = [], []
    def cloud(m):
        if len(clouds)<15:
            xyz = read_points_numpy(m,field_names=["x","y","z"],skip_nans=True).reshape(-1,3)
            clouds.append((m.header.frame_id,*profile(*xyz.T)))
    def scan(m):
        stats = distances(m)
        scans.append((m.header.frame_id,reason(stats,True,True) or "clear",stats[-1]))
    n.create_subscription(PointCloud2,"/velodyne_points/points",cloud,qos)
    n.create_subscription(LaserScan,"/scan",scan,qos)
    end = time.monotonic()+10
    while time.monotonic()<end and (len(clouds)<15 or len(scans)<15):
        rclpy.spin_once(n,timeout_sec=.15)
    print("Scans:",len(scans),Counter((f,s) for f,s,d in scans))
    if scans:
        print("Front min/max m:",min(d for f,s,d in scans),max(d for f,s,d in scans))
    print("Clouds:",len(clouds),set(c[0] for c in clouds))
    if clouds and len(set(c[0] for c in clouds))==1:
        hits = np.vstack([c[1] for c in clouds])
        points = np.vstack([c[2] for c in clouds])
        print("Near hits:",len(hits),"[range m, angle deg, z m] sensor frame")
        if len(hits):
            print(np.round(np.percentile(hits,[0,50,100],axis=0),3))
        print("Central strip |y| < 0.20 m: x bin start, count, z min/max m")
        for a in range(4,15):
            z = points[(abs(points[:,1])<.2)&(points[:,0]>=a/10)&(points[:,0]<(a+1)/10),2]
            if len(z):
                print(a/10,len(z),round(float(z.min()),3),round(float(z.max()),3))
    n.destroy_node()
    rclpy.shutdown()


if __name__=="__main__":
    main()
