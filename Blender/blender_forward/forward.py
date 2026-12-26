"""Presentation-only constrained velocities and regenerated IK."""
import sys,json,hashlib,csv
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"blender_walk"))
import gait
OUT = gait.BASE/"blender_forward"

def axes(p):
    angle = (p[1:,2]+p[:-1,2])/2
    return np.column_stack((np.cos(angle),np.sin(angle)))

def forward(p):
    # Alternate projection onto a heading cone and a fixed endpoint displacement.
    u = axes(p)
    side = np.column_stack((-u[:,1],u[:,0]))
    v = np.diff(p[:,:2],axis=0)
    goal = p[-1,:2]-p[0,:2]
    weight = np.linalg.norm(v,axis=1)
    weight /= weight.sum()
    slope = .55
    for _ in range(500):
        f,l = (v*u).sum(1),(v*side).sum(1)
        edge = np.maximum(0,(f+slope*abs(l))/(1+slope**2))
        along = np.where(abs(l)<=slope*f,f,edge)
        along[along<.00015] = 0
        v = along[:,None]*u+np.clip(l,-slope*along,slope*along)[:,None]*side
        error = goal-v.sum(0)
        if np.linalg.norm(error)<1e-10:
            break
        v += weight[:,None]*error
    else:
        raise ValueError("Endpoint constraint failed")
    p[1:,:2] = p[0,:2]+v.cumsum(0)
    p[-1,:2] = p[0,:2]+goal

def build(path):
    src = gait.BASE/"blender_walk"
    meta = json.loads((src/"walk.json").read_text())
    file = src/"walk.csv"
    assert hashlib.sha256(file.read_bytes()).hexdigest()==meta["walk_sha256"]
    old = np.loadtxt(file,delimiter=",",skiprows=1,usecols=(0,1,2))
    p = old.copy()
    c,_,meshes = gait.rig.load(path)
    calf = meshes["calf"][0].copy()
    calf[:,2] += gait.L
    a,cut,b,d = [meta["events"][k]-1 for k in ("scan_A","RESUME_CUT","scan_B","scan_C")]
    q = np.tile([0.,.98,-1.96]*4,(len(p),1))
    spans = [(0,a),(a+71,cut-1),(cut,b),(b+71,d)]
    for start,end in spans:
        segment = p[start:end+1]
        if end==cut-1:
            segment[:,:2] = segment[0,:2]
        else:
            forward(segment)
        edges = gait.steps(segment)
        for j,leg in enumerate(gait.LEGS):
            targets = gait.foot(segment,leg,edges)
            q[start:end+1,3*j:3*j+3] = [gait.leg_pose(r,leg,t[:2],t[2],calf) for r,t in zip(segment,targets)]
    for j,k in enumerate(("hip","thigh","calf")):
        v = q[:,j::3]
        assert c[k+"_position_min"]<=v.min()<=v.max()<=c[k+"_position_max"]
    for i in (a,b,d):
        assert np.allclose(p[i:i+72],old[i:i+72]) and np.allclose(q[i:i+72],q[i])
    delta = np.diff(p[:,:2],axis=0)
    delta[cut-1] = 0
    for h in (p[1:,2],p[:-1,2]):
        dot = (delta*np.column_stack((np.cos(h),np.sin(h)))).sum(1)
        assert dot.min()>-1e-8
    change = np.linalg.norm(old[:,:2]-p[:,:2],axis=1)
    meta["edit"] = dict(max_m=float(change.max()),median_m=float(np.median(change)),
                        reverse_frames=int((dot < -1e-8).sum()),cut_frame=cut+1)
    print(meta["edit"],"max joint step",abs(np.diff(q,axis=0)).max())
    dest = OUT/"walk.csv"
    OUT.mkdir(exist_ok=True,parents=True)
    with dest.open("w",newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(file.read_text().splitlines()[0].split(","))
        writer.writerows(np.column_stack((p,q)))
    meta["walk_sha256"] = hashlib.sha256(dest.read_bytes()).hexdigest()
    (OUT/"walk.json").write_text(json.dumps(meta,indent=2))

if __name__=="__main__":
    build(Path(sys.argv[1]))
