"""Bind archived VLM choices and three Velodyne snapshots to the presentation clock."""
import csv, hashlib, io, json, sys, zipfile
from pathlib import Path
import numpy as np
BASE = Path(__file__).resolve().parents[3]/"outputs"
OUT = BASE/"blender_evidence"
EP = "guided_20261223_170637/"
DIR = "outputs/robotics/unitree_go2/"

def build(path):
    OUT.mkdir(exist_ok=True,parents=True)
    meta = json.loads((BASE/"blender_forward/walk.json").read_text())
    track = BASE/"blender_trajectory/track.csv"
    for file,key in [(path,"sha256"),(track,"track_sha256")]:
        if hashlib.sha256(file.read_bytes()).hexdigest()!=meta[key]:
            raise ValueError(file)
    with track.open() as f:
        rows = list(csv.DictReader(f))
    times = np.array([int(r["source_ns"]) for r in rows])
    assert len(rows)==1996 and np.all(np.diff(times)>=0)
    events,scans = [],[]
    with zipfile.ZipFile(path) as z:
        for i in range(44):
            base = DIR+("" if i<=32 else "resume_0bm2glkz/")+EP
            key = f"choice_{i:02d}"
            e = json.loads(z.read(base+key+".json"))
            if not e.get("answer"):
                key += "_retry1"
                e = json.loads(z.read(base+key+".json"))
            action = e["answer"]["action"]
            assert action in e["context"]["options"] and e["done_reason"]=="stop"
            frame = int(np.searchsorted(times,e["stamp"]))+1
            events.append(dict(id=i,frame=frame,source=key,stamp=e["stamp"],model=e["model"],
                               action=action,cue=e["answer"].get("cue",""),outcome=e["outcome"]))
        for letter in "ABC":
            key = "scan_"+letter
            with np.load(io.BytesIO(z.read(base+key+".npz")),allow_pickle=False) as data:
                rgb = int(data["d455_image_stamp_ns"].item())
                lidar = int(data["velodyne_points_points_stamp_ns"].item())
                points = data["velodyne_points_points"]
                assert rgb==meta["captures"][key] and abs(rgb-lidar)<=100000000
                assert data["velodyne_points_points_frame"].item()=="velodyne"
                points = points[np.isfinite(points).all(axis=1)]
                points = points[np.linalg.norm(points,axis=1)<=8]
                angles = np.arctan2(points[:,1],points[:,0])
                points = points[np.argsort(angles)]
                np.save(OUT/(letter+".npy"),points)
            (OUT/(letter+".png")).write_bytes(z.read(base+key+".png"))
            tag = json.loads(z.read(base+key+".json"))["tag"]
            start = meta["events"][key]
            scans.append(dict(letter=letter,start=start,end=start+71,rgb_ns=rgb,lidar_ns=lidar,
                              tag=tag,returns=len(points)))
        status = json.loads(z.read(base+"status.json"))
        report = json.loads(z.read(base+"report.json"))
    frames = [e["frame"] for e in events]
    assert all(x<y for x,y in zip(frames,frames[1:])),frames
    assert [e["frame"] for e in events if e["action"]=="CHECK"]==[s["start"] for s in scans]
    manifest = dict(events=events,scans=scans,cut=meta["events"]["RESUME_CUT"],
                    state=status["state"],identity=report["identity"],approval=report["formal_approval"])
    (OUT/"evidence.json").write_text(json.dumps(manifest,indent=2))
    print(frames,scans,manifest["state"],manifest["approval"])

if __name__=="__main__":
    build(Path(sys.argv[1]))
