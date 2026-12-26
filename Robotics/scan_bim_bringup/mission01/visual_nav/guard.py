"""Motion primitives and fail-closed checks for an isolated simulator."""
import math
import numpy as np
from laser_check import LaserFault, describe
def wrap(a):
    return math.remainder(a,2*math.pi)

def scan_state(scan):
    r=np.asarray(scan.ranges,dtype=float)
    a=scan.angle_min+scan.angle_increment*np.arange(len(r))
    good=np.isfinite(r)&(r>=max(.01,scan.range_min))&(r<=scan.range_max)
    if good.sum()<100 or r[good].min()<.55:
        raise LaserFault(describe(scan,r,a,good))
    ranges={}
    for name,yaw in (("LEFT",.61),("FORWARD",0.),("RIGHT",-.61)):
        sector=good&(abs(a-yaw)<.35)
        ranges[name]=round(float(r[sector].min()),3) if sector.sum()>=6 else None
    front=good&(abs(a)<.70)
    ranges["ahead"]=float(r[front].min()) if front.sum()>=12 else 0.
    return ranges

def options(ranges):
    actions=["STOP","INSPECT"]
    for a in ("LEFT","RIGHT"):
        if (ranges[a] or 0)>.75:
            actions.append(a)
    if ranges["ahead"]>1.30 and (ranges["FORWARD"] or 0)>1.30:
        actions.append("FORWARD")
    return actions

def command(action,start,current,ranges,step):
    x,y,a=start
    dx,dy=current[0]-x,current[1]-y
    delta=wrap(current[2]-a)
    if action not in ("FORWARD","LEFT","RIGHT") or action not in options(ranges):
        raise RuntimeError("Action unavailable")
    if action=="FORWARD":
        s=dx*math.cos(a)+dy*math.sin(a)
        cross=-dx*math.sin(a)+dy*math.cos(a)
        if abs(cross)>.18 or abs(delta)>.32 or s<-.10:
            raise RuntimeError("Off course")
        return .14,float(np.clip(-.9*delta-.7*cross,-.18,.18)),step-s
    if math.hypot(dx,dy)>.22:
        raise RuntimeError("Turn drift")
    error=(.61 if action=="LEFT" else -.61)-delta
    return 0.,float(np.clip(error,-.24,.24)),abs(error)

def accept(answer,allowed,prior):
    from policy import validate
    a=validate(answer,allowed)["action"]
    if a=="INSPECT":
        return "HOLD" if prior!="HOLD" else "CANDIDATE"
    return a

