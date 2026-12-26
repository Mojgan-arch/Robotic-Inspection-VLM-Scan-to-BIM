"""Independent projection check and offline decision audit."""
import argparse, base64, html, io, json, zipfile
from pathlib import Path
import numpy as np
from reason import OUT, ROOT, SOURCE
from memory import RUN


def project(point,pose,K):
    """Previous nominal surface to normalized horizontal image coordinate."""
    delta=np.array([19.85-point[0],18.2-point[1],point[2]])-pose[:3]
    q=-pose[3:6]
    x,y,z=delta+2*np.cross(q,np.cross(q,delta)+pose[6]*delta)
    if x<=0:
        return None
    u,v=K[2]-K[0]*y/x,K[5]-K[4]*z/x
    return round(u/640*1000,1) if 0<=u<640 and 0<=v<480 else None


def audit(obs,expected,has_prior):
    visible=obs["visibility"]
    action={"absent":"SEARCH","visible":"INSPECT","uncertain":"CLARIFY"}[visible]
    gap=None
    if visible=="visible" and expected is not None:
        gap=round(abs(obs["center_x"]-expected),1)
    if action!=obs["intent"] or visible=="uncertain":
        status="Uncertain or conflicting model output"
    elif visible=="absent":
        status="Expected surface missing" if expected is not None else "No current detection"
    elif not has_prior:
        status="New candidate"
    elif expected is None:
        status="No projected match"
    elif gap>250:
        status="Position conflict"
    else:
        status="Position consistent"
    if status not in ("New candidate","Position consistent","No current detection"):
        action="CLARIFY"
    if visible=="absent" and expected is None:
        task="Review another field of view"
    elif visible!="visible" or (has_prior and (gap is None or gap>250)):
        task="Recheck target association"
    elif not has_prior:
        task="Compare a second view of this candidate"
    else:
        task="Inspect the reported evidence gap across views"
    return dict(status=status,intent=action,expected_x=expected,gap=gap,identity_verified=False,
                evidence_task=task,position_consistent=None if gap is None else bool(gap<=250))


def build(archive):
    memory=json.loads((SOURCE/"memory.json").read_text())
    rows=[]
    with zipfile.ZipFile(archive) as z:
        for v in memory["views"]:
            key=v["id"]
            r=json.loads((OUT/(key+".json")).read_text())
            if r["sha256"]!=v["sha256"] or r["view"]!=key:
                raise ValueError("Stale observation")
            stem="preflight" if key=="preflight" else "scan_"+key
            priors=r["prior"]["landmarks"]
            with np.load(io.BytesIO(z.read(f"{RUN}/{stem}.npz")),allow_pickle=False) as data:
                if int(data["d455_image_stamp_ns"])!=v["stamp_ns"]:
                    raise ValueError("Capture timestamp mismatch")
                expected=project(priors[0]["position_m"],data["d455_image_pose"],data["K"]) if priors else None
            r["review"]=audit(r["observation"],expected,bool(priors))
            r["image"]=v["image"]
            rows.append(r)
    (OUT/"review.json").write_text(json.dumps(rows,indent=2))
    render(rows)


def render(rows):
    cards=[]
    for r in rows:
        obs,a=r["observation"],r["review"]
        src=base64.b64encode((ROOT/r["image"]).read_bytes()).decode()
        markers=""
        for value,color in [(obs["center_x"] if obs["visibility"]=="visible" else None,"#3affc2"),
                            (a["expected_x"],"#ffcf54")]:
            if value is not None:
                markers+=f'<i style="left:{value/10}%;background:{color}"></i>'
        facts="".join(f'<dt>{caption}</dt><dd>{html.escape(obs[k])}</dd>' for k,caption in
                      [("relation","Visual evidence"),("alternative","Alternative explanation"),
                       ("missing","Evidence gap"),("next_check","Suggested visual check")])
        history=", ".join(r["prior"]["prior_views"]) or "None"
        gap="No comparison" if a["gap"] is None else f'{a["gap"]/10:.1f}% of image width'
        cards.append(f"""<article><div><header>VIEW {r['view'].upper()} <b>{a['intent']}</b></header>
        <section><img alt="Go2 camera" src="data:image/png;base64,{src}">{markers}</section>
        <p>Earlier views | {history}</p></div><div><h2>{a['status']}</h2>
        <small>Horizontal difference | {gap}</small><p><strong>{a["evidence_task"]}</strong></p><dl>{facts}</dl></div></article>""")
    template=Path(__file__).with_name("template.html").read_text(encoding="utf8")
    (OUT/"index.html").write_text(template.replace("{{cards}}","".join(cards)),encoding="utf8")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--archive",type=Path,default=Path.home()/"Downloads/Telegram Desktop"/(RUN+".zip"))
    build(p.parse_args().archive)
