"""Offline inspection of one Go2 RGB-D episode."""
import argparse, base64, hashlib, io, json, runpy, sys, zipfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT/"src/scan_bim"
OUT = ROOT/"outputs/vlm/integrated_vlm"
DEFAULT = Path.home()/"Downloads/Telegram Desktop/onboard_20261222_024105.zip"
sys.path[:0] = [str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/go2_inspection"),
                *(str(SRC/k) for k in ("active_perception","task_planning","visual_reasoning","inspection"))]
import onboard, reader, reason, planner
from onboard_io import STATIONS, locate, project, fusion
from plates import png
summarize = runpy.run_path(str(SRC/"reliability/policy.py"))["summarize"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf8")
    tmp.replace(path)


class Model:
    def __init__(self, digest, mode):
        self.digest, self.mode, self.calls = digest, mode, []
        self.cache = OUT/"cache"
        self.cache.mkdir(parents=True, exist_ok=True)

    def __call__(self, endpoint, body):
        if body["model"] != reader.MODEL:
            raise ValueError("Unexpected model")
        key = sha(json.dumps([self.digest,endpoint,body],sort_keys=True).encode())
        path = self.cache/(key+".json")
        hit = path.exists() and self.mode != "fresh"
        self.calls.append(dict(endpoint=endpoint,key=key,cached=hit))
        print(len(self.calls), endpoint, "cached" if hit else "inference", key[:10])
        if hit:
            return json.loads(path.read_text(encoding="utf8"))
        if self.mode == "replay":
            raise SystemExit(f"Missing replay response {path}. Run auto mode first.")
        result = reader.api(endpoint,body)
        raw = {k:result[k] for k in ("done","done_reason","response","total_duration","eval_count") if k in result}
        if "message" in result:
            raw["message"] = dict(content=result["message"]["content"])
        if raw.get("done") and raw.get("done_reason")=="stop":
            save(path,raw)
        return raw


def capture(path):
    frames = []
    with zipfile.ZipFile(path) as z:
        for label in STATIONS:
            names = [n for n in z.namelist() if n.split("/")[-1]==label+".npz"]
            if len(names)!=1:
                raise ValueError("Expected exactly one "+label)
            with np.load(io.BytesIO(z.read(names[0])),allow_pickle=False) as a:
                episode = str(a["episode"])
                stamp = int(a["d455_image_stamp_ns"])
                if str(a["station"])!=label or not episode or stamp<=0:
                    raise ValueError("Invalid provenance")
                image, cloud, crop, base, camera = locate(a)
                if not all(np.isfinite(x).all() for x in (cloud,base,camera)) or not len(cloud):
                    raise ValueError("Invalid geometry")
                rgb = png(image)
                row = dict(station=label,stamp=stamp,sha=sha(rgb),camera=camera.tolist(),
                           pedestal=base.tolist(),episode=episode)
                if frames and (episode!=frames[0][0]["episode"] or stamp<=frames[-1][0]["stamp"]):
                    raise ValueError("Mixed or unordered episode")
                if any(f[0]["sha"]==row["sha"] for f in frames):
                    raise ValueError("Repeated image")
                xyz = a["d455_points"].astype(float)
                uv = project(xyz,a["K"])
                r,g,b = image[uv[:,1],uv[:,0]].T.astype(float)
                brown = (g>.51*r)&(r>1.3*g)&(g>1.15*b)&(b>.22*g)&(xyz[:,0]<3.6)
                x,y,zq,w = a["d455_points_pose"][3:]
                skew = np.array([[0,-zq,y],[zq,0,-x],[-y,x,0]])
                world = xyz[brown]@(np.eye(3)+2*w*skew+2*skew@skew).T+camera
                _,rotation,offset = fusion.align(world)
                row["local_eye"] = (camera@rotation.T-offset).tolist()
                center = round(np.median(uv[brown,0])*1000/639) if brown.any() else None
                frames.append((row,rgb,cloud,None if crop is None else png(crop),center))
    return frames


def process(frames, model, dest):
    rows, images, clouds, observations = [], [], [], []
    for row,rgb,cloud,patch,center in frames:
        label = row["station"]
        print(label, row["episode"])
        (dest/(label+".png")).write_bytes(rgb)
        trials = []
        if patch:
            (dest/(label+"_plate.png")).write_bytes(patch)
            for seed in (42,71,173):
                def infer(endpoint,body):
                    body["options"].update(seed=seed,temperature=0 if seed==42 else .4)
                    return model(endpoint,body)
                try:
                    trials.append(reader.read(patch,infer))
                except (ValueError,RuntimeError,KeyError,AttributeError) as exc:
                    trials.append(dict(error=str(exc)))
        votes = summarize(trials,label,sha(patch)) if patch else dict(
            source=label,sha=None,states=[],support=0,entropy_bits=None,conflict=False,tag=None)
        print(votes["states"])
        row.update(tag=votes["tag"],votes=votes,trials=trials)
        rows.append(row)
        images.append(base64.b64encode(rgb).decode())
        clouds.append(cloud)
    assessment = onboard.evaluate(dest,images,rows,clouds,model)
    assessment["episode"] = rows[0]["episode"]
    save(dest/"assessment.json",assessment)
    for row,rgb,_,_,center in frames:
        known = [r["station"] for r in rows if r["stamp"]<row["stamp"]
                 and np.linalg.norm(np.subtract(r["pedestal"],row["pedestal"]))<=.30]
        prior = dict(prior_views=[o["view"] for o in observations],
                     landmarks=[dict(views=known)] if known else [])
        obs = reason.observe(rgb,prior,model)
        observations.append(dict(view=row["station"],prior=prior,observation=obs,
                                 review=dict(expected_x=center)))
    plan = planner.plan(observations,model)
    save(dest/"planning.json",dict(observations=observations,plan=plan))
    from publish import finish
    finish(dest,assessment,observations,plan,model,frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path,nargs="?",default=DEFAULT)
    parser.add_argument("--mode",choices=["auto","fresh","replay"],default="auto")
    args = parser.parse_args()
    if not args.archive.is_file():
        parser.error(f"Missing {args.archive}. Supply the path to the onboard ZIP.")
    source = args.archive.read_bytes()
    frames = capture(io.BytesIO(source))
    dest = OUT/sha(source)
    dest.mkdir(parents=True,exist_ok=True)
    print(dest)
    def run():
        if args.mode=="replay":
            digest = (dest/"model.txt").read_text()
        else:
            digest = next(m["digest"] for m in reader.api("tags")["models"] if m["name"]==reader.MODEL)
        process(frames,Model(digest,args.mode),dest)
        (dest/"model.txt").write_text(digest)
    run() if args.mode=="replay" else reader.serve(run)


if __name__=="__main__":
    main()

