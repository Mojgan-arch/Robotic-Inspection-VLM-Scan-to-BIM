"""Offline inspection of one provisional assembly. No motion interface."""
import json, math, sys, hashlib
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
V=ROOT/"outputs/vlm"
OUT=V/"inspection"
F=V/"mission01/fusion"
sys.path.insert(0,str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/visual_nav"))
from local_nav import api
from policy import MODEL


def evidence(p):
    views=[k for k,s in zip("ABC",p["box_coverage_ABC"]) if s>=.6]
    ratio=p["multi"]/p["cells"] if p["cells"] else 0
    return dict(name=p["name"],views=views,overlap=round(ratio,4),
                supported=len(views)>=2 and ratio>=.30,boxes=p["box_coverage_ABC"])


def unit(x):
    return x/np.linalg.norm(x)


def visibility(points,eye,target,mask):
    forward=unit(target-eye)
    right=unit(np.cross(forward,[0,0,1]))
    up=np.cross(right,forward)
    x,y,z=((points-eye)@np.stack([right,up,forward]).T).T
    u=np.floor(80+87*x/np.maximum(z,.01)).astype(int)
    v=np.floor(60-87*y/np.maximum(z,.01)).astype(int)
    valid=(z>.1)&(u>=0)&(u<160)&(v>=0)&(v<120)
    idx=v[valid]*160+u[valid]
    buf=np.full(19200,np.inf)
    np.minimum.at(buf,idx,z[valid])
    hit=(z[valid]<=buf[idx]+.02)&mask[valid]
    return np.count_nonzero(hit)/int(mask.sum())


def rank(points,mask,old):
    target=np.median(points[mask],axis=0)
    candidates=[]
    for a in range(-60,61,15):
        for h in (0,20,40):
            az,el=map(math.radians,(a,h))
            axis=np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)])
            eye=target+1.5*axis
            if eye[1]>=-.2 or eye[2]<.12:
                continue
            vis=visibility(points,eye,target,mask)
            angle=min(math.degrees(math.acos(np.clip(axis@unit(o-target),-1,1))) for o in old)
            score=.75*vis+.25*min(angle/45,1)
            candidates.append(dict(az=a,elevation=h,eye_m=eye.round(3).tolist(),
                aim_m=target.round(3).tolist(),visible=round(vis,4),novel_deg=round(angle,1),score=round(score,4)))
    best=sorted(candidates,key=lambda c:-c["score"])
    return [c for c in best if c["visible"]>=.25 and c["score"]>=best[0]["score"]-.10][:3]


def select(name,options,request,infer):
    if not options:
        return None,"no feasible projection"
    facts=[{k:c[k] for k in ("az","elevation","visible","novel_deg")} for c in options]
    prompt=("Select the best camera for visual evidence of "+name+". "+request+
        " Balance visible fraction of recorded points and angular novelty. Prefer low elevation if similar. "
        "Reply only with the index digit. "+json.dumps(dict(enumerate(facts))))
    raw=infer("generate",dict(model=MODEL,stream=False,raw=True,
        prompt="<|im_start|>user\n"+prompt+"<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n",
        options=dict(temperature=0,num_ctx=4096,num_predict=12,seed=42,stop=["\n"])))
    digit=raw.get("response","").strip()
    if raw.get("done") is True and raw.get("done_reason")=="stop" and digit in map(str,range(len(options))):
        return int(digit),MODEL
    return None,"unvalidated choice"


def completion(parts,identified,verified):
    return bool(identified and parts and all(p["supported"] and p["name"] in verified for p in parts))


def run(infer=api):
    fusion=json.loads((F/"fusion.json").read_text())
    plan=json.loads((V/"task_planning/plan.json").read_text())
    tree=json.loads((V/"task_planning/hierarchy.json").read_text())
    reviews=json.loads((V/"visual_reasoning/review.json").read_text())
    if plan["candidate_views"]!=list("ABC") or tree["clarification_required"]:
        raise ValueError("Check upstream association")
    for r in reviews:
        if hashlib.sha256((ROOT/r["image"]).read_bytes()).hexdigest()!=r["sha256"]:
            raise ValueError("Image mismatch")
    cloud=np.loadtxt(F/"assembly.ply",skiprows=12)
    xyz=cloud[:,:3]
    old=[np.array(t["R"])@t["pose"][:3]-t["offset"] for t in fusion["transforms"]]
    tasks={c["task"]:c["question"] for n in tree["nodes"] for c in n["children"]}
    parts=[]
    for p in fusion["parts"]:
        if p["id"]==0:
            continue
        row=evidence(p)
        mask=cloud[:,6]==p["id"]
        if mask.sum()!=p["cells"] or (cloud[mask,7]>=2).sum()!=p["multi"]:
            raise ValueError("Check fusion counts")
        parts.append(row)
        if row["supported"]:
            continue
        question=tasks.get("CHECK_COUPLING","Resolve shaft detail") if p["id"]==4 else "Confirm component boundary and connection"
        if p["id"]==3:
            question+=". "+tasks.get("CHECK_NAMEPLATE","Look for a readable tag")
        options=rank(xyz,mask,old)
        index,source=select(p["name"],options,question,infer)
        row.update(question=question,options=options,index=index,selector=source)
        print(row["name"],index,source,flush=True)
    result=dict(frame=fusion["frame"],prior_cameras_m=np.round(old,3).tolist(),parts=parts,
        next_gate=tree["first_open"],identity_check=tasks.get("CHECK_NAMEPLATE"),
        identity_verified=plan["identity_verified"],complete=completion(parts,plan["identity_verified"],set()),
        gaps=[r["observation"]["missing"] for r in reviews if r["view"] in plan["candidate_views"]])
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"inspection.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    return result


if __name__=="__main__":
    run()

