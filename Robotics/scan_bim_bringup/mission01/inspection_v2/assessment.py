"""Three-view coverage is independent of plate agreement."""
import base64
import numpy as np
from itertools import combinations
from onboard import evaluate
from onboard_io import consensus, locate
from plates import png


def assess(dest, rows, api):
    identity = consensus(rows)
    report = dict(identity=identity, coverage="REINSPECT", formal_approval=False)
    if identity=="HUMAN_REVIEW":
        return dict(report,coverage="HUMAN_REVIEW")
    for group in combinations(rows,3):
        if consensus(group)!="TAG_MATCH":
            continue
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
            return dict(report,error=str(exc))
        return dict(report,coverage=result["visual_disposition"],assessment=result)
    return dict(report,reason="Need three distinct views including a matching plate pair")
