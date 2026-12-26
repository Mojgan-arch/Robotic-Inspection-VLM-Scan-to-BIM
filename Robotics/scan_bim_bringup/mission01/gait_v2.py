"""Pure Go2 v2 planning and feedback functions. SI units, body axes x forward, y left."""
import math
import numpy as np
from route import angle

LEGS = ("lf","rf","lh","rh")
NOMINAL = np.array([[.19,.13],[.19,-.13],[-.19,.13],[-.19,-.13]])


def smooth(x):
    u = min(1.,max(0.,x))
    return u*u*(3-2*u)


def attitude(q):
    roll = math.atan2(2*(q.w*q.x+q.y*q.z),1-2*(q.x*q.x+q.y*q.y))
    pitch = math.asin(np.clip(2*(q.w*q.y-q.z*q.x),-1,1))
    return roll,pitch


def foothold(progress, run, rise):
    """Return along-track touchdown correction, added swing clearance and support residual."""
    if progress < -.14 or progress > 5*run+.14:
        return 0.,0.,0.
    edge = round(progress/run)*run
    d = edge-progress
    if not -.14 <= d <= .14:
        return 0.,0.,0.
    # A short last stance before the edge, followed by a target inside the tread.
    reach = (.05+d) if -.05 < d <= .045 else min(0.,d-.065) if d>.045 else 0.
    lift = min(.085,rise-.017)*smooth((.14-abs(d))/.085)
    residual = .025*math.tanh(-d/.025)*smooth((.14-abs(d))/.09)
    return reach,lift,residual


def route_speed(stage,p,goal,model,attitude_error,contacts):
    x,y,yaw = p
    dx,dy = goal[0]-x,goal[1]-y
    dist = math.hypot(dx,dy)
    if dist < .105:
        return 0.,0.,True
    heading = math.atan2(dy,dx)
    if stage=="up" and model is not None:
        heading = -math.pi/2+math.atan2(dx,np.clip(-dy,.55,.70))
    err = angle(heading-yaw)
    turn = float(np.clip(1.25*err,-.30,.30))
    if abs(err)>.19:
        return 0.,turn,False
    limit = .15 if stage=="line_up" else .11
    if stage=="up":
        limit = .085 if model is not None else .10
    if stage=="down":
        limit = .08
    factor = 1.-.45*smooth((attitude_error-.08)/.19)
    if sum(contacts)<3:
        factor *= .85
    return min(limit,max(.055,dist*.45))*factor,turn,False


class Feedback:
    def __init__(self):
        self.last = None
        self.v = 0.
        self.shift = np.zeros(2)
        self.unsupported = None
        self.last_seen = None
        self.best_y = None

    def update(self,now,stage,p,goal,model,feet,contacts,angles,rates):
        if not np.isfinite([now,*p,*angles,*rates,*feet.flatten()]).all():
            raise RuntimeError("Nonfinite state")
        dt = .04 if self.last is None else min(.12,max(0.,now-self.last))
        self.last = now
        if self.last_seen is None:
            if not all(contacts):
                raise RuntimeError("Four foot contacts required before motion")
            self.last_seen = np.full(4,float(now))
        self.last_seen[contacts] = now
        if max(now-self.last_seen)>.65:
            raise RuntimeError("Contact missing for a full stride")
        if sum(contacts)<2:
            if self.unsupported is None:
                self.unsupported = now
            if now-self.unsupported>.16:
                raise RuntimeError("Insufficient support")
            self.v = 0.
            return 0.,0.,False,np.zeros((5,3))
        self.unsupported = None
        roll,pitch = angles
        ramp = smooth((p[1]-13.35)/.48)*smooth((17.15-p[1])/.48) if stage=="down" else 0.
        target_pitch = .15*ramp
        if stage=="up" and model is not None:
            edge,run,rise = model
            progress = edge-p[1]
            target_pitch = -.17*smooth((progress+.24)/.42)*smooth((5*run+.28-progress)/.45)
        error = pitch-target_pitch
        v,w,done = route_speed(stage,p,goal,model,max(abs(roll),abs(error)),contacts)
        self.v = min(v,self.v+.25*dt)
        control = np.zeros((5,3))
        if stage=="line_up" or (stage=="up" and model is None):
            if self.best_y is None:
                self.best_y = p[1]
            self.best_y = min(self.best_y,p[1])
            retreat = p[1]-self.best_y
            if retreat>.12:
                raise RuntimeError(f"Approach retreat {retreat:.3f} m in scan odometry")
            self.v = min(self.v,.105)
            self.shift.fill(0.)
            return self.v,w,done,control
        # Unload the pair about to climb while retaining a lateral support bias.
        bias = np.zeros(2)
        for i,(fx,fy) in enumerate(feet):
            if stage=="up" and model is not None and v>0:
                a = p[2]+math.pi/2
                f = progress + fx*math.cos(a)-fy*math.sin(a)+self.v*.125
                reach,lift,dz = foothold(f,run,rise)
                control[i,:2] = reach,lift
                bias -= NOMINAL[i]*lift*.42
            else:
                dz = 0.
            lateral = np.sign(NOMINAL[i,1])
            fore = np.sign(NOMINAL[i,0])
            z = lateral*(.065*roll+.005*rates[0])-fore*(.06*error+.004*rates[1]+.014*ramp)
            control[i,2] = np.clip(z+dz,-.036,.036)
        centroid = feet[contacts].mean(axis=0)
        desired = np.clip(.15*centroid+bias,-.023,.023)
        self.shift += np.clip(desired-self.shift,-.08*dt,.08*dt)
        control[4,:2] = self.shift
        return self.v,w,done,control
