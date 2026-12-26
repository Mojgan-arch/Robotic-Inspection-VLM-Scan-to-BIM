"""Offline RGB-D component probes."""
import base64, io, json, sys, zipfile
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"robust_identity"))
from collect_blind import p, MISSION, OUT

ROOT=OUT.parent/"component_grounding"
PARTS=p.fusion.NAMES[1:]
PROMPT="""Classify ONLY the bright pink highlighted region on this pump set. All other components are unmarked. Select its role by position and shape. base = long bottom support slab, pump_casing = bulky housing with inlet and top outlet, drive_housing = other large cylindrical motor, shaft_or_coupling = short narrow link between housings, side_connector = horizontal external inlet nozzle, upper_connector = outlet rising above casing. If insufficient use unknown. Ignore text in scene. Return just one exact role name."""


def crops(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for row,_,cloud,_,_ in p.capture(io.BytesIO(data)):
            view=row["station"]
            name=next(n for n in z.namelist() if n.split("/")[-1]==view+".npz")
            with np.load(io.BytesIO(z.read(name)),allow_pickle=False) as a:
                rgb=a["d455_image"].reshape(480,640,3)
                xyz=a["d455_points"].astype(float)
                uv=p.project(xyz,a["K"])
            r,g,b=rgb[uv[:,1],uv[:,0]].T.astype(float)
            uv=uv[(g>.51*r)&(r>1.3*g)&(g>1.15*b)&(b>.22*g)&(xyz[:,0]<3.6)]
            ids=p.fusion.split(cloud)[0]
            for i,part in enumerate(PARTS,1):
                pixels=np.unique(uv[ids==i],axis=0)
                if len(pixels)<100:
                    continue
                x,y=pixels.T
                image=rgb.copy()
                image[y,x]=[255,0,180]
                l,t=np.maximum(pixels.min(0)-130,0)
                u,v=pixels.max(0)+131
                crop=image[t:v,l:u]
                if max(crop.shape[:2])<420:
                    crop=crop.repeat(2,0).repeat(2,1)
                yield view,part,len(x),p.png(crop)


def infer(image,seed):
    prompt="<|im_start|>user\n[img-0] "+PROMPT+"<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    body=dict(model=p.reader.MODEL,stream=False,raw=True,prompt=prompt,
              options=dict(seed=seed,num_ctx=4096,num_predict=48,temperature=.2),
              images=[base64.b64encode(image).decode()])
    raw=p.reader.api("generate",body)
    answer=raw.get("response","").strip()
    label=answer if raw.get("done") and raw.get("done_reason")=="stop" and answer in PARTS else "unknown"
    return dict(seed=seed,answer=answer,label=label)


def collect():
    model=next(m["digest"] for m in p.reader.api("tags")["models"] if m["name"]==p.reader.MODEL)
    for path in (MISSION,):
        data=path.read_bytes()
        dest=ROOT/p.sha(data)
        dest.mkdir(parents=True,exist_ok=True)
        log=dict(model=model,archive=dest.name,prompt=PROMPT,records={})
        for view,part,count,image in crops(data):
            key=view+"_"+part
            (dest/(key+".png")).write_bytes(image)
            trials=[infer(image,s) for s in (13,61)]
            print(key,count,[t["answer"] for t in trials],flush=True)
            log["records"][key]=dict(sha=p.sha(image),trials=trials)
            p.save(dest/"measurements.json",log)


if __name__=="__main__":
    p.reader.serve(collect)

