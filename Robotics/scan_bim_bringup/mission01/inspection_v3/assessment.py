"""Evaluate the newest observation with two independent earlier stations."""
import base64
import math
import numpy as np
from itertools import combinations
from onboard import evaluate
from onboard_io import consensus, locate
from plates import png


def groups(rows):
    if len(rows)<3:
        return
    for a,b in reversed(list(combinations(rows[:-1],2))):
        group = (a,b,rows[-1])
        if consensus(group)=="TAG_MATCH" and all(
                math.dist(x["camera"],y["camera"])>=.35 for x,y in combinations(group,2)):
            yield group


def assess(dest, rows, api):
    identity = consensus(rows)
    report = dict(identity=identity,coverage="REINSPECT",formal_approval=False,missing=["distinct pump views"])
    if identity=="HUMAN_REVIEW" or any(math.dist(a["pedestal"],b["pedestal"])>.30
                                      for a,b in combinations(rows,2)):
        return dict(report,coverage="HUMAN_REVIEW",missing=["resolve asset conflict"])
    for group in groups(rows):
        images,clouds=[],[]
        for row in group:
            with np.load(dest/(row["label"]+".npz"),allow_pickle=False) as data:
                rgb,cloud,*_ = locate(data)
            images.append(base64.b64encode(png(rgb)).decode())
            clouds.append(cloud)
        if len(set(images))<3:
            continue
        try:
            result = evaluate(dest,images,list(group),clouds,api)
        except (ValueError,RuntimeError,KeyError,TypeError,OSError) as exc:
            return dict(report,error=str(exc),missing=["valid joint review"])
        missing = [k for k,p in result["support"].items()
                   if not p["supported"] or result["vlm"][k]!="VISIBLE"]
        state = result["visual_disposition"]
        if state=="REQUEST_EVIDENCE":
            state="REINSPECT"
        return dict(report,coverage=state,assessment=result,missing=missing or (
            [] if state=="COMPLETE" else ["additional view requested"]))
    return report
def read_plate(patch, reader, api):
    trials = []
    for seed in (42,71,173):
        def infer(endpoint,body):
            body["options"].update(seed=seed,temperature=0 if seed==42 else .4)
            return api(endpoint,body)
        try:
            trials.append(reader(patch,infer))
        except (ValueError,RuntimeError,KeyError,OSError,AttributeError,TypeError) as exc:
            trials.append(dict(tag=None,error=str(exc)))
    tags = [r["tag"] for r in trials if r["tag"]]
    other = next((t for t in tags if t!="P-01"),None)
    return dict(tag=other or ("P-01" if len(tags)>=2 else None),trials=trials,
                conflict=bool(other))
