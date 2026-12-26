"""Adaptive second-look selection for paired Gazebo cameras."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from plates import OUT, png
from reader import MODEL, read, serve


def isolate(rgb):
    if rgb.shape != (720,1280,3) or rgb.dtype != np.uint8:
        raise ValueError("Unexpected RGB layout")
    r,g,b = rgb.transpose(2,0,1)
    mask = (r>140)&(g>120)&(b<100)
    y,x = np.where(mask[350:710,300:980])
    if len(x)<4000:
        return None
    l,t = int(x.min()+300),int(y.min()+350)
    w,h = int(np.ptp(x)+1),int(np.ptp(y)+1)
    if not (180<w<620 and 55<h<220 and 2.2<w/h<4.6 and len(x)>.42*w*h
            and l>300 and t>350 and l+w<980 and t+h<710):
        return None
    return png(rgb[t-10:t+h+10,l-20:l+w+20])


def search(frames, infer=read, target="P-01"):
    log, found, conflicts, unresolved = [], [], [], []
    seen = set()
    for j in range(4):
        votes = []
        for i in (2*j,2*j+1):
            frame = frames[f"view{i}"]
            sha = hashlib.sha256(frame.tobytes()).hexdigest()
            crop = isolate(frame)
            if sha in seen or crop is None:
                result = dict(tag=None,reason="duplicate or unclear")
            else:
                result = infer(crop)
            seen.add(sha)
            log.append(dict(view=i, sha256=sha, **result))
            votes.append(result["tag"])
            if len(votes)==1 and votes[0] not in (None,target):
                break
        if votes == [target,target]:
            found.append(j)
        elif len(set(votes)-{None})>1:
            conflicts.append(j)
        elif None in votes:
            unresolved.append(j)
    if conflicts or len(found)>1:
        action = "HUMAN_REVIEW"
    elif unresolved or not found:
        action = "REINSPECT"
    else:
        action = "TAG_MATCH"
    return dict(model=MODEL,target=target,action=action,stations=found,conflicts=conflicts,
                unresolved=unresolved, observations=log, reviewer_approved=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    path = parser.parse_args().archive
    with np.load(path,allow_pickle=False) as data:
        frames = {f"view{i}":data[f"view{i}"] for i in range(8)}
    result = serve(lambda:search(frames))
    folder = OUT / hashlib.sha256(path.read_bytes()).hexdigest()
    folder.mkdir(exist_ok=True,parents=True)
    for k,frame in frames.items():
        (folder/f"{k}.png").write_bytes(png(frame))
    (folder/"candidate.json").write_text(json.dumps(result,indent=2))
    print(folder,result["action"])


if __name__ == "__main__":
    main()
