"""Replay a recorded view with historical context. No ROS interface."""
import argparse, hashlib, json, sys
from memory import ROOT, OUT, context

sys.path.insert(0,str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/visual_nav"))
from policy import ACTIONS, MODEL, propose
from local_nav import api


def decide(memory, key, infer=api):
    view=next(v for v in memory["views"] if v["id"]==key)
    t=view["stamp_ns"]
    pose=next((r[1:] for r in reversed(memory["track"]) if r[0]<t),[19.85,18.2,3.14159265])
    image=(ROOT/view["image"]).read_bytes()
    if hashlib.sha256(image).hexdigest()!=view["sha256"]:
        raise ValueError("Image changed since memory build")
    prior=context(memory,t,*pose,ACTIONS)
    state=dict(allowed=list(ACTIONS),history=[],spatial_memory=prior,
               mode="Offline only. Prefer novel headings if searching. Historical sightings cannot prove current visibility.")
    return dict(model=MODEL,view=key,prior=prior,proposal=propose(infer,image,state))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("key",choices=["preflight","A","B","C"])
    key=parser.parse_args().key
    result=decide(json.loads((OUT/"memory.json").read_text()),key)
    (OUT/f"proposal_{key}.json").write_text(json.dumps(result,indent=2))
    print(result["proposal"])
