"""Build an offline presentation track from the two recorded odometry segments."""
import csv, hashlib, io, json, sys, zipfile
from pathlib import Path
import numpy as np

SHA = "9fbdd93cccec5caed8afd350c00e849472d8220c673d4ec10cef96e60afb886b"
BASE = "outputs/robotics/unitree_go2/"
EP = "guided_20261223_170637/"
FPS, SPEED, HOLD = 24, 6, 72
OUT = Path(__file__).resolve().parents[3]/"outputs/blender_trajectory"

def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Expected the pinned lab ZIP")
    dirs = [BASE+EP,BASE+"resume_0bm2glkz/"+EP]
    with zipfile.ZipFile(path) as z:
        def read(i,file):
            return z.read(dirs[i]+file)
        runs = [list(csv.DictReader(io.StringIO(read(i,"travel.csv").decode()))) for i in range(2)]
        if json.loads(read(1,"resume.json"))["last"]!=runs[0][-1]:
            raise ValueError("Resume mismatch")
        if read(0,"scan_A.npz")!=read(1,"scan_A.npz"):
            raise ValueError("A changed")
        times = {}
        for e in json.loads(read(1,"evidence.json")):
            with np.load(io.BytesIO(read(1,e["label"]+".npz")),allow_pickle=False) as scan:
                stamp = int(scan["d455_image_stamp_ns"].item())
            if stamp!=e["stamp"]:
                raise ValueError("Capture timestamp mismatch")
            times[e["label"]]=stamp
        if list(times)!=["scan_A","scan_B","scan_C"]:
            raise ValueError(times)
    return runs,times

def smooth(a):
    # Filter each contiguous recording independently. Keep both boundary poses.
    b = a.copy()
    for chunk in np.split(np.arange(len(a)),np.flatnonzero(np.diff(a[:,0])>5e8)+1):
        for j,i in enumerate(chunk):
            if 0<j<len(chunk)-1:
                near = chunk[max(0,j-7):j+8]
                w = np.exp(-.5*((a[near,0]-a[i,0])/2.4e8)**2)
                b[i,1:] = np.average(a[near,1:],axis=0,weights=w)
    return b

def reconstruct(runs,times):
    frames,events,stats = [],{},[]
    def emit(p,t,run,label):
        frames.append([len(frames)+1,run,int(t),*map(float,p),label])
    for run,rows in enumerate(runs):
        a = np.array([[int(r["stamp_ns"]),*[float(r[k]) for k in ("x","y","yaw")]] for r in rows])
        if not np.isfinite(a).all() or np.any(np.diff(a[:,0])<=0):
            raise ValueError("Bad telemetry")
        a[:,3] = np.unwrap(a[:,3])
        b = smooth(a)
        stats.append(dict(rows=len(a),start_ns=int(a[0,0]),end_ns=int(a[-1,0]),
                          max_filter_shift_m=float(np.linalg.norm(b[:,1:3]-a[:,1:3],axis=1).max())))
        if run:
            events["RESUME_CUT"] = len(frames)+1
        emit(b[0,1:],b[0,0],run,"cut" if run else "start")
        labels = ["scan_A"] if not run else ["scan_B","scan_C"]
        seen = []
        end = b[-1].copy()
        if run:
            end[0] = times["scan_C"]
            b = np.vstack((b,end))
        clock = 0.
        for left,right in zip(b,b[1:]):
            t,u = left[0],right[0]
            match = [k for k in labels if t<times[k]<=u]
            if match:
                key, = match
                seen.append(key)
                events[key] = len(frames)+1
                for _ in range(HOLD):
                    emit(left[1:],times[key],run,key)
                if key!="scan_C":
                    emit(right[1:],u,run,"post_capture")
                continue
            if u-t>5e8:
                emit(left[1:],t,run,"gap_hold")
                emit(right[1:],u,run,"gap_end")
                continue
            prev = clock
            clock += (u-t)*1e-9*FPS/SPEED
            count = round(clock)-round(prev)
            for j in range(count):
                alpha = (round(prev)+j+.5-prev)/(clock-prev)
                emit(left[1:]+alpha*(right[1:]-left[1:]),t+alpha*(u-t),run,"track")
        if seen!=labels:
            raise ValueError(seen)
        if not run:
            emit(b[-1,1:],b[-1,0],run,"interrupted")
    return frames,dict(fps=FPS,speed=SPEED,hold=HOLD,events=events,captures=times,
                       segments=stats,sha256=SHA,frames=len(frames))

def save(path):
    rows,report = reconstruct(*load(path))
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"track.csv").open("w",newline="") as file:
        w = csv.writer(file)
        w.writerow("frame,run,source_ns,x,y,yaw,event".split(","))
        w.writerows(rows)
    report["track_sha256"] = hashlib.sha256((OUT/"track.csv").read_bytes()).hexdigest()
    (OUT/"timeline.json").write_text(json.dumps(report,indent=2))
    print(report)

if __name__=="__main__":
    save(Path(sys.argv[1]))

