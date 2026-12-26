"""Offline body-frame stair evidence. No motion interface."""
import sys
import numpy as np


def faces(points):
    x,y,z = points.T
    valid = (abs(y)<.21)&(abs(z)<.6)&(x>.35)&(x<2.4)
    x,y,z = x[valid],y[valid],z[valid]
    h,e = np.histogram(x,bins=np.arange(.35,2.411,.01))
    rows = []
    for i in np.argsort(-h):
        if h[i]<80:
            break
        center = e[i]+.005
        if any(abs(center-r[0])<.08 for r in rows):
            continue
        take = abs(x-center)<.025
        lo,hi = np.percentile(z[take],[.5,99.5])
        if hi-lo<.04:
            continue
        wall = take & (z>lo+.004)&(z<hi-.004)
        if wall.sum()<40 or min((y[wall]<-.03).sum(),(y[wall]>.03).sum())<10:
            continue
        slope,pos = np.polyfit(y[wall],x[wall],1)
        if np.percentile(abs(x[wall]-pos-slope*y[wall]),90)<.006:
            rows.append((pos,lo,hi))
    return np.array(sorted(rows)).reshape(-1,3)


def spacing(rows):
    if len(rows)<3:
        return None
    diff = np.diff(rows[:,[0,2]],axis=0)
    run,rise = np.median(diff,axis=0)
    if .18<run<.5 and .06<rise<.18 and np.all(abs(diff-[run,rise])<[.03,.02]):
        return float(run),float(rise)
    return None


if __name__=="__main__":
    with np.load(sys.argv[1],allow_pickle=False) as data:
        rows = faces(data["d455_base"])
        print("Body x, visible low, visible high (m)",np.round(rows,4))
        print("Candidate run and rise (m)",spacing(rows))
