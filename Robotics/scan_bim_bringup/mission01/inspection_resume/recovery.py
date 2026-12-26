"""Single-episode V3.1 recovery. No ROS imports or motion on import."""
import csv, hashlib, io, json, math, tempfile, time, zipfile
from pathlib import Path
import numpy as np

EP="guided_20261223_170637"
SHA="551984b1fe081c8d353fe715b75f38b950443a976d0fae5506579a398df448fb"
ODOM="/go2_scan_odom"
KEYS=("/scan","/imu/data",ODOM)


def restore(root):
    source=root/EP/"onboard.zip"
    payload=source.read_bytes()
    if hashlib.sha256(payload).hexdigest()!=SHA:
        raise ValueError("Wrong checkpoint archive")
    dest=Path(tempfile.mkdtemp(prefix="resume_",dir=root))/EP
    dest.mkdir()
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        for name in ("scan_A.npz","scan_A.json","scan_A.png","scan_A_plate.png","evidence.json",
                     "preflight.npz","choice_32.json"):
            (dest/name).write_bytes(z.read(name))
        row=list(csv.DictReader(io.StringIO(z.read("travel.csv").decode())))[-1]
        assert_stage=row["stage"]
        if assert_stage!="turn_32":
            raise ValueError("Unexpected checkpoint")
        meta=dict(parent_sha256=SHA,episode=EP,last=row,resumed=True,independent_restart=False)
        (dest/"resume.json").write_text(json.dumps(meta,indent=2))
    print("RESUME OUTPUT",dest,flush=True)
    return dest


def load(dest):
    history=json.loads((dest/"choice_32.json").read_bytes())["context"]["history"]
    evidence=json.loads((dest/"evidence.json").read_bytes())
    if history[-1]["action"]!="CHECK" or len(evidence)!=1 or evidence[0]["label"]!="scan_A":
        raise ValueError("Invalid A history")
    return history,evidence


def base(pose,mount):
    x,y,z,w=pose[3:]
    axis=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    rotation=np.eye(3)+2*w*axis+2*axis@axis
    tx,ty,tz,yaw=mount
    c,s=math.cos(yaw),math.sin(yaw)
    rot=rotation@np.array([[c,s,0],[-s,c,0],[0,0,1]])
    pos=pose[:3]-rot@np.array([tx,ty,tz])
    return float(pos[0]),float(pos[1]),math.atan2(rot[1,0],rot[0,0])


def anchor(dest,mount,start):
    prior=[]
    for label in ("preflight","scan_A"):
        with np.load(dest/(label+".npz"),allow_pickle=False) as a:
            if str(a["episode"])!=EP or str(a["station"])!=label:
                raise ValueError("Episode mismatch")
            prior.append(base(a["d455_points_pose"],mount))
    first,station=prior
    xy=load(dest)[0][-1]["xy"]
    def bearing(a,b):
        return math.atan2(b[1]-a[1],b[0]-a[0])
    yaw=start[2]+bearing(first,station)-bearing(start,xy)
    if (not all(map(math.isfinite,first+station)) or
        abs(math.dist(first[:2],station[:2])-math.dist(start[:2],xy))>.08 or
        abs(math.remainder(yaw-first[2],math.tau))>.04):
        raise ValueError("Archived camera alignment inconsistent")
    return (*first[:2],math.remainder(yaw,math.tau))


def stamps(data):
    return tuple(data[k].header.stamp.sec*10**9+data[k].header.stamp.nanosec for k in KEYS)


def stable(sample,spin,zero,clock=time.monotonic):
    end=clock()+10
    first=last=None
    count=0
    while clock()<end:
        zero()
        spin(.08)
        try:
            pose,tilt,now,times=sample()
        except RuntimeError as exc:
            if str(exc).startswith("Missing or stale "):
                count=0
                continue
            raise
        if tilt>.18 or not all(map(math.isfinite,pose)):
            raise RuntimeError("Unstable stationary pose")
        seq=(now,*times)
        if last and any(a<b for a,b in zip(seq,last)):
            raise RuntimeError("Time reversed")
        if max(abs(now-t) for t in times)>250000000:
            count=0
            continue
        if last and not all(a>b for a,b in zip(seq,last)):
            continue
        last=seq
        if count==0 or math.dist(first[:2],pose[:2])>.04 or abs(math.remainder(first[2]-pose[2],math.tau))>.06:
            first=pose
            count=0
        count+=1
        if count>=6:
            return pose,tilt,now
    raise RuntimeError("No stable sensor window within 10 seconds")


def check_pose(saved,pose,stamp,guide):
    old=tuple(float(saved[k]) for k in ("x","y","yaw"))
    d=math.dist(old[:2],pose[:2])
    dy=abs(math.remainder(old[2]-pose[2],math.tau))
    offset=guide.nearest(pose[:2])[1]
    print(f"RESUME delta_m={d:.3f} yaw_deg={math.degrees(dy):.2f} corridor_m={offset:.3f} pose={pose}",flush=True)
    if not (stamp>int(saved["stamp_ns"]) and d<=.18 and dy<=.35 and offset<=.40):
        raise RuntimeError("Pose or clock discontinuity. Do not restart live.")
