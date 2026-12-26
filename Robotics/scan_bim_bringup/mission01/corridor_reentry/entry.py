"""Bounded forward re-entry for a single recorded Gazebo stop."""
import math
import time
import numpy as np


def corridor(guide,xy):
    return float(guide.nearest(xy)[1])


def plan(guide,saved,pose,stamp):
    x,y,a=pose
    before=corridor(guide,pose[:2])
    old=tuple(float(saved[k]) for k in ("x","y","yaw"))
    if not (stamp>int(saved["stamp_ns"]) and math.dist(old[:2],pose[:2])<=.18
            and abs(math.remainder(a-old[2],math.tau))<=.35):
        raise RuntimeError("Checkpoint discontinuity")
    if before<=.40:
        return 0.,before
    if before>.43 or math.dist((x,y),(2.834,5.518))>.06 or abs(math.remainder(a-.64,math.tau))>.10:
        raise RuntimeError("Outside measured recovery region")
    for cm in range(18,31):
        length=cm/100
        offsets=[corridor(guide,(x+r*math.cos(a),y+r*math.sin(a))) for r in np.linspace(0,length,cm+1)]
        if offsets[-1]<=.335 and max(offsets)<=before+.001:
            return length,offsets[-1]
    raise RuntimeError("No inward segment")


def free(points):
    q=points[np.isfinite(points).all(axis=1)]
    x,y,z=q.T
    front=x[(x>0)&(abs(y)<.55)]
    reasons=[]
    if len(q)<500:
        reasons.append("finite<500")
    if len(front)<25:
        reasons.append("front<25")
    radius=np.hypot(x,y)
    if len(q) and radius.min()<.55:
        reasons.append("horizontal_range<0.55")
    if reasons:
        nearest=q[radius.argmin()].tolist() if len(q) else None
        raise RuntimeError(f"Cloud guard {reasons} finite={len(q)} front={len(front)} nearest_xyz_m={nearest}")
    return float(front.min())


def isolated_rear(points):
    q=points[np.isfinite(points).all(axis=1)]
    x,y,_=q.T
    r=np.hypot(x,y)
    near=r<.55
    return (len(q)>=500 and np.count_nonzero((x>0)&(abs(y)<.55))>=25
            and 1<=near.sum()<=2 and np.all(x[near]<-.46)
            and (near.sum()==1 or compact_pair(q[near])))


def compact_pair(pair):
    delta=np.linalg.norm(pair[1]-pair[0])
    angles=np.arctan2(pair[:,1],-pair[:,0])
    return 0<delta<=.04 and 0<np.ptp(angles)<=math.radians(1)


class Hold:
    def __init__(self):
        self.used=False
        self.remaining=0

    def check(self,points,stamp,moving,halt):
        if self.remaining:
            halt()
            if stamp<self.last or stamp-self.first>350000000:
                raise RuntimeError("Cloud hold discontinuity")
            if stamp==self.last:
                return None
        try:
            clear=free(points)
        except RuntimeError:
            halt()
            if self.used or not moving or not isolated_rear(points):
                raise
            self.used=True
            self.first=self.last=stamp
            self.remaining=2
            return None
        if self.remaining:
            self.last=stamp
            self.remaining-=1
        return None if self.remaining else clear


def motion(start,pose,guide,length):
    dx,dy=pose[0]-start[0],pose[1]-start[1]
    c,s=math.cos(start[2]),math.sin(start[2])
    along=dx*c+dy*s
    offset=corridor(guide,pose[:2])
    if not (-.035<=along<=length+.07 and abs(dy*c-dx*s)<=.065
            and abs(math.remainder(pose[2]-start[2],math.tau))<=.15
            and offset<=min(.43,corridor(guide,start[:2])+.015)):
        raise RuntimeError("Re-entry drift")
    return along,offset


def execute(guide,saved,observe,send,stop,live,log,clock=time.monotonic):
    start,stamp,clear=observe()
    length,goal=plan(guide,saved,start,stamp)
    summary=f"ENTRY offset={corridor(guide,start[:2]):.3f} forward={length:.2f} expected={goal:.3f} clear={clear:.3f}"
    print(summary,flush=True)
    print(summary,file=log)
    if clear<length+.90:
        raise RuntimeError("Insufficient clearance")
    if not live:
        print("ENTRY DRY_NO_MOTION",flush=True)
        return
    if not length:
        return
    end=clock()+6
    last=stamp
    last_change=clock()
    try:
        while clock()<end:
            pose,t,radius=observe()
            if t<last or t-stamp>6000000000 or t-last>350000000:
                raise RuntimeError("Clock discontinuity")
            if t>last:
                last_change=clock()
            if clock()-last_change>.25:
                raise RuntimeError("Clock stalled")
            last=t
            progress,offset=motion(start,pose,guide,length)
            print(t,progress,offset,radius,file=log)
            if progress>=length or (progress>=.14 and offset<=.33):
                return
            if radius<.90+length-max(0.,progress):
                raise RuntimeError("Path closed")
            send(.075)
        raise RuntimeError("Re-entry timeout")
    finally:
        stop()
