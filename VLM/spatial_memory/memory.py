"""Offline semantic memory for one bypass episode. No ROS or truth inputs."""
import argparse, base64, csv, hashlib, io, json, math, zipfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
VLM = ROOT/"outputs/vlm"
OUT = VLM/"spatial_memory"
RUN = "bypass_20261221_015443"
REPLAY = VLM/"navigation/20261221_124709"


def cell(x,y):
    return math.floor(x/.5), math.floor(y/.5)


def visits(track):
    cells = {}
    last = None
    for t,x,y,yaw in track:
        key = cell(x,y)
        row = cells.setdefault(key,dict(cell=key,entries=0,first_ns=t))
        row["entries"] += int(key!=last)
        row["last_ns"] = t
        last = key
    return list(cells.values())


def landmark(data, parts):
    """Approximate visible casing surface in the nominal route frame."""
    depth = data["d455_depth_image"].view("<f4").reshape(480,640)
    fx,_,cx,_,fy,cy,*_ = data["K"]
    if str(data["d455_depth_image_encoding"])!="32FC1" or min(fx,fy)<=0:
        raise ValueError("Expected registered float depth and calibrated camera")
    if abs(int(data["d455_depth_image_stamp_ns"])-int(data["d455_image_stamp_ns"]))>75000000:
        raise ValueError("RGB/depth timing mismatch")
    u,v = np.meshgrid(np.arange(640),np.arange(480))
    mask = np.zeros_like(depth,dtype=bool)
    for part in parts:
        if not part["name"].startswith(("pump body","pump casing")):
            continue
        x,y,X,Y = part["bbox_2d"]
        mask |= (abs(u-(x+X)*.32)<(X-x)*.16)&(abs(v-(y+Y)*.24)<(Y-y)*.12)
    mask &= np.isfinite(depth)&(depth>.2)&(depth<6)
    if mask.sum()<100:
        return None
    d = depth[mask]
    local = np.stack([d,(cx-u[mask])*d/fx,(cy-v[mask])*d/fy],axis=1)
    pose = data["d455_depth_image_pose"]
    q = pose[3:6]
    world = local+2*np.cross(q,np.cross(q,local)+pose[6]*local)+pose[:3]
    xyz = np.median(world,axis=0)
    return [19.85-xyz[0],18.2-xyz[1],xyz[2]]


def clusters(views):
    groups=[]
    for view in views:
        xyz=view["surface_m"]
        if xyz is None:
            continue
        group=next((g for g in groups if all(math.dist(xyz,p)<=1 for p in g["points"])),None)
        if group is None:
            group=dict(label="pump candidate",identity_verified=False,points=[],views=[])
            groups.append(group)
        group["points"].append(xyz)
        group["views"].append(view["id"])
        group["median_m"]=np.median(group["points"],axis=0).tolist()
    return groups


def recall(memory,x,y,yaw,allowed):
    seen={tuple(r["cell"]) for r in memory["cells"]}
    scored={}
    for name,offset in [("LEFT",.61),("FORWARD",0),("RIGHT",-.61)]:
        if name not in allowed:
            continue
        keys={cell(x+d*math.cos(yaw+offset),y+d*math.sin(yaw+offset)) for d in (.5,1,1.5,2)}
        scored[name]=round(len(keys-seen)/len(keys),3)
    nearby=sorted((dict(distance_m=round(math.dist((x,y),g["median_m"][:2]),3),
                        label=g["label"],views=g["views"],identity_verified=False,
                        position_m=g["median_m"]) for g in memory["landmarks"]),key=lambda g:g["distance_m"])
    return dict(visited=cell(x,y) in seen,novelty=scored,landmarks=nearby,
                instruction="Recall only. Unvisited does not mean clear. Check current sensors.")


def build(archive):
    detections=json.loads((VLM/"mission01/qwen3_vl/detections.json").read_text())
    views=[]
    with zipfile.ZipFile(archive) as z:
        def read(name):
            return z.read(RUN+"/"+name)
        rows=csv.DictReader(io.StringIO(read("travel.csv").decode()))
        track=[[int(r["stamp_ns"]),*[float(r[k]) for k in ("x","y","yaw")]] for r in rows]
        if not track or any(a[0]>b[0] for a,b in zip(track,track[1:])):
            raise ValueError("Invalid track order")
        for key in ("preflight","A","B","C"):
            stem=key if key=="preflight" else "scan_"+key
            png=read(stem+".png")
            src=VLM/("navigation" if key=="preflight" else "mission01")/(stem+".png")
            if png!=src.read_bytes():
                raise ValueError(f"Image mismatch {key}")
            decision=json.loads((REPLAY/(key+".json")).read_text())
            parts=detections["views"].get(key,{}).get("parts",[])
            with np.load(io.BytesIO(read(stem+".npz")),allow_pickle=False) as data:
                t=int(data["d455_image_stamp_ns"])
                pose=data["d455_image_pose"]
                point=landmark(data,parts) if decision["visible"] else None
                views.append(dict(id=key,stamp_ns=t,sha256=hashlib.sha256(png).hexdigest(),
                    camera_xy=[19.85-pose[0],18.2-pose[1]],decision=decision,
                    parts=parts,surface_m=point,image=str(src.relative_to(ROOT).as_posix())))
    if any(a["stamp_ns"]>=b["stamp_ns"] for a,b in zip(views,views[1:])):
        raise ValueError("Invalid view order")
    return dict(run=RUN,frame="nominal bypass metres",model=detections["model"],
                track=track,cells=visits(track),views=views,landmarks=clusters(views))


def snapshot(memory,t):
    track=[r for r in memory["track"] if r[0]<=t]
    views=[v for v in memory["views"] if v["stamp_ns"]<=t]
    return dict(track=track,cells=visits(track),views=views,landmarks=clusters(views))


def context(memory,t,x,y,yaw,allowed):
    past=snapshot(memory,t-1)
    result=recall(past,x,y,yaw,allowed)
    result["prior_views"]=[v["id"] for v in past["views"]]
    result["recent_cells"]=[r["cell"] for r in sorted(past["cells"],key=lambda c:c["last_ns"])[-6:]]
    return result


def report(m):
    payload=[]
    for view in m["views"]:
        t=view["stamp_ns"]
        past=snapshot(m,t)
        prev=snapshot(m,t-1)
        pose=prev["track"][-1][1:] if prev["track"] else [19.85,18.2,math.pi]
        payload.append(dict(view=view,src=base64.b64encode((ROOT/view["image"]).read_bytes()).decode(),
            cells=past["cells"],targets=past["landmarks"],
            prior=context(m,t,*pose,["FORWARD","LEFT","RIGHT"])))
    (OUT/"contexts.json").write_text(json.dumps({v["view"]["id"]:v["prior"] for v in payload},indent=2))
    html=Path(__file__).with_name("viewer.html").read_text(encoding="utf8")
    bundle=json.dumps(dict(items=payload,track=m["track"]),allow_nan=False).replace("<",r"\u003c")
    (OUT/"index.html").write_text(html.replace("__DATA__",bundle),encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--archive",type=Path,default=Path.home()/"Downloads/Telegram Desktop"/(RUN+".zip"))
    parser.add_argument("--query",type=float,nargs=3,metavar=("X","Y","YAW_RAD"))
    args=parser.parse_args()
    file=OUT/"memory.json"
    if args.query:
        print(json.dumps(recall(json.loads(file.read_text()),*args.query,["LEFT","FORWARD","RIGHT"]),indent=2))
    else:
        m=build(args.archive)
        OUT.mkdir(exist_ok=True,parents=True)
        file.write_text(json.dumps(m,allow_nan=False))
        report(m)
        print(len(m["track"]),len(m["cells"]),sum(c["entries"]>1 for c in m["cells"]),m["landmarks"])

