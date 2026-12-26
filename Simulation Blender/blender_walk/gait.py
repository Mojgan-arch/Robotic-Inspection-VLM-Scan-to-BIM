"""Offline FK-checked diagonal gait synthesis in metres and radians."""
import csv, json, hashlib, sys
from pathlib import Path
import numpy as np
from math import sin,cos,atan2,acos,hypot,pi

BASE = Path(__file__).resolve().parents[3]/"outputs"
OUT = BASE/"blender_walk"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"blender_go2"))
import rig
LEGS = rig.LEGS
L,D,H = .213,.0955,.26122347604133916

def rot(a):
    return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])

def clean(raw):
    # Smooth within each motion segment, fixing the boundary poses.
    p = raw.copy()
    for i in range(1,len(p)-1):
        ids = np.arange(max(0,i-10),min(len(p),i+11))
        p[i] = np.average(raw[ids],axis=0,weights=np.exp(-.5*((ids-i)/4)**2))
    h = (p[1:,2]+p[:-1,2])/2
    axis = np.column_stack((np.cos(h),np.sin(h)))
    weight = np.ones(len(p))
    weight[[0,-1]] = 0
    for _ in range(250):
        for parity in (0,1):
            i = np.arange(parity,len(h),2)
            v = axis[i]
            dot = ((p[i+1,:2]-p[i,:2])*v).sum(1)
            correction = np.maximum(0,-dot)/(weight[i]+weight[i+1])
            p[i,:2] -= (weight[i]*correction)[:,None]*v
            p[i+1,:2] += (weight[i+1]*correction)[:,None]*v
        delta = p[:,:2]-raw[:,:2]
        p[:,:2] = raw[:,:2]+delta/np.maximum(1,np.linalg.norm(delta,axis=1)/.09)[:,None]
        if _%25==0 and (np.diff(p[:,:2],axis=0)*axis).sum(1).min()>-1e-6:
            break
    return p

def solve(x,y,z,side):
    down = (y*y+z*z-D*D)**.5
    hip = atan2(y,-z)-atan2(side*D,down)
    knee = -acos((x*x+down*down)/(2*L*L)-1)
    thigh = atan2(-x,down)-knee/2
    return hip,thigh,knee

def fk(q,side):
    a,b,k = q
    down = L*(cos(b)+cos(b+k))
    return np.array([-L*(sin(b)+sin(b+k)),side*D*cos(a)+down*sin(a),side*D*sin(a)-down*cos(a)])

def leg_pose(p,leg,xy,lift,calf):
    end,side = LEGS[leg]
    x,y = rot(-p[2])@(xy-p[:2])-[end*.1934,side*.0465]
    z = .02393-H+lift
    for _ in range(4):
        q = solve(x,y,z,side)
        a,b,k = q
        normal = np.array([-sin(b+k)*cos(a),sin(a),cos(b+k)*cos(a)])
        bottom = z+H+np.min(calf@normal)
        if abs(bottom-lift)<1e-7:
            break
        z += lift-bottom
    assert np.linalg.norm(fk(q,side)-[x,y,z])<1e-6
    assert abs(bottom-lift)<1e-5
    return q

def steps(p):
    travel = np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)+.24*abs(np.diff(p[:,2]))
    boundaries = [0]
    for i in range(1,len(p)):
        if i-boundaries[-1]>=4 and travel[boundaries[-1]:i].sum()>=.121:
            boundaries.append(i)
    if boundaries[-1]!=len(p)-1:
        boundaries.append(len(p)-1)
    if boundaries[-1]-boundaries[-2]<4 and len(boundaries)>2:
        boundaries.pop(-2)
    if len(boundaries)==2:
        boundaries.insert(1,(len(p)-1)//2)
    return boundaries

def foot(p,leg,edges):
    end,side = LEGS[leg]
    nominal = np.array([r[:2]+rot(r[2])@[end*.1934,side*.142] for r in p])
    result = np.zeros((len(p),3))
    anchor = nominal[0]
    for j,(lo,hi) in enumerate(zip(edges,edges[1:])):
        result[lo:hi+1,:2] = anchor
        if (j%2==0)!=(end==side):
            continue
        target = nominal[(hi+edges[j+2])//2] if j+3<len(edges) else nominal[-1]
        t = np.linspace(0,1,hi-lo+1)
        result[lo:hi+1,:2] = anchor+(3*t*t-2*t**3)[:,None]*(target-anchor)
        result[lo:hi+1,2] = min(.043,.32*np.linalg.norm(target-anchor))*np.sin(pi*t)**2
        anchor = target
    return result

def generate(path):
    c,_,meshes = rig.load(path)
    calf = meshes["calf"][0].copy()
    calf[:,2] += L
    src = BASE/"blender_trajectory"
    info = json.loads((src/"timeline.json").read_text())
    track = src/"track.csv"
    assert hashlib.sha256(track.read_bytes()).hexdigest()==info["track_sha256"]
    raw = np.loadtxt(track,delimiter=",",skiprows=1,usecols=(3,4,5))
    a,cut,b,d = info["events"].values()
    poses = raw.copy()
    angles = np.tile([0.,.98,-1.96]*4,(len(raw),1))
    ranges = [(0,a-1),(a+info["hold"]-2,cut-2),(cut-1,b-1),(b+info["hold"]-2,d-1)]
    for start,last in ranges:
        sl = slice(start,last+1)
        p = clean(raw[sl])
        poses[sl] = p
        edges = steps(p)
        print(start,last,len(edges),np.diff(edges).min())
        for j,leg in enumerate(LEGS):
            targets = foot(p,leg,edges)
            angles[sl,3*j:3*j+3] = [leg_pose(r,leg,t[:2],t[2],calf) for r,t in zip(p,targets)]
    for j,k in enumerate(("hip","thigh","calf")):
        v = angles[:,j::3]
        assert c[k+"_position_min"]<=v.min()<=v.max()<=c[k+"_position_max"]
    diff = np.linalg.norm(poses[:,:2]-raw[:,:2],axis=1)
    print("deviation",diff.max(),np.median(diff))
    print("max angle change",np.abs(np.diff(angles,axis=0)).max())
    for arr in (raw,poses):
        heading = (arr[:-1,2]+arr[1:,2])/2
        f = (np.diff(arr[:,:2],axis=0)*np.stack([np.cos(heading),np.sin(heading)],1)).sum(1)
        f[cut-2]=0
        print("reverse metres", -np.minimum(f,0).sum(), f.min())
    return poses,angles,info,raw

if __name__=="__main__":
    poses,angles,meta,raw = generate(Path(sys.argv[1]))
    OUT.mkdir(exist_ok=True,parents=True)
    file = OUT/"walk.csv"
    keys = [leg+"_"+k for leg in LEGS for k in ("hip","thigh","calf")]
    with file.open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x","y","yaw",*keys])
        writer.writerows(np.column_stack((poses,angles)))
    meta["walk_sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
    meta["synthetic_gait"] = True
    (OUT/"walk.json").write_text(json.dumps(meta,indent=2))
