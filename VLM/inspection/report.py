"""Build the portable review from recorded outputs."""
import json,base64,hashlib
from pathlib import Path
from inspect_plan import OUT,V,ROOT,F,visibility,unit
import numpy as np, math

def fixed_height(data):
    cloud=np.loadtxt(F/"assembly.ply",skiprows=12)
    ids={p["name"]:p["id"] for p in json.loads((F/"fusion.json").read_text())["parts"]}
    old=np.array(data["prior_cameras_m"])
    z=float(np.median(old[:,2]))
    for p in data["parts"]:
        if p.get("index") is None:
            continue
        target=np.array(p["options"][p["index"]]["aim_m"])
        radius=math.sqrt(1.5**2-(z-target[2])**2)
        options=[]
        for a in range(-60,61,15):
            b=math.radians(a)
            eye=np.array([target[0]+radius*math.sin(b),target[1]-radius*math.cos(b),z])
            if eye[1]>=-.2:
                continue
            vis=visibility(cloud[:,:3],eye,target,cloud[:,6]==ids[p["name"]])
            angle=min(math.degrees(math.acos(np.clip(unit(eye-target)@unit(o-target),-1,1))) for o in old)
            if vis>=.25:
                options.append(dict(az=a,elevation=round(math.degrees(math.asin((z-target[2])/1.5)),1),
                    eye_m=eye.round(3).tolist(),aim_m=target.tolist(),visible=round(vis,4),
                    novel_deg=round(angle,1),score=.75*vis+.25*min(angle/45,1)))
        p["fixed"]=max(options,key=lambda c:c["score"],default=None)


def render():
    data=json.loads((OUT/"inspection.json").read_text())
    fixed_height(data)
    (OUT/"height_review.json").write_text(json.dumps(data,indent=2))
    data["photos"]=[]
    for row in json.loads((V/"visual_reasoning/review.json").read_text()):
        if row["view"] in ("A","B","C"):
            image=(ROOT/row["image"]).read_bytes()
            if hashlib.sha256(image).hexdigest()!=row["sha256"]:
                raise ValueError("Image mismatch")
            data["photos"].append(base64.b64encode(image).decode())
    page=Path(__file__).with_name("viewer.html").read_text(encoding="utf-8-sig")
    (OUT/"index.html").write_text(page.replace("@DATA",json.dumps(data).replace("<",r"\u003c")),encoding="utf8")

if __name__=="__main__":
    render()
