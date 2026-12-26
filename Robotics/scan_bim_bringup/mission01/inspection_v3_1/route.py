"""Declared commissioning corridor, metres in a nominal start-aligned frame."""
import math

STAIRS = [
    ("line_up",19.85,16.3), ("up",19.85,12.85),
    ("cross",17.95,12.85), ("down",17.95,17.55)]
OUT = [("west",1.05,6.), ("north",1.05,18.2), ("east",19.85,18.2)]
BACK = [("exit",17.95,18.2), ("west_return",1.05,18.2),
        ("south",1.05,6.), ("scan_A",3.,6.), ("scan_B",4.,6.),
        ("scan_C",5.,6.), ("scan_D",6.,6.)]


def angle(x):
    return math.remainder(x,2*math.pi)


def steer(pose, goal, terrain=False, face=None):
    x,y,a = pose
    dx,dy = goal[0]-x,goal[1]-y
    dist = math.hypot(dx,dy)
    delta = angle((math.atan2(dy,dx) if face is None else face)-a)
    done = dist<.105 if face is None else abs(delta)<.07
    if done:
        return 0.,0.,True
    v = 0.
    if face is None and abs(delta)<(.18 if terrain else .32):
        v = min(.105 if terrain else .16,max(.075,.35*dist))
    w = max(-.26,min(.26,.9*delta))
    return v,w,False


def projected(anchor, initial, current):
    phi = angle(anchor[2]-initial[2])
    dx,dy = current[0]-initial[0],current[1]-initial[1]
    return (anchor[0]+math.cos(phi)*dx-math.sin(phi)*dy,
            anchor[1]+math.sin(phi)*dx+math.cos(phi)*dy,angle(current[2]+phi))
