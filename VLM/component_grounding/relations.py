"""Full-scene relational pass using pooled boundaries and unlabeled metric bounds."""
from probe import p, ROOT, PARTS, MISSION, np, io, json, zipfile, base64

QUESTION="""Identify the magenta region in this pump set using its position in the full image and depth measurements. Ignore text in scene. Choose one letter only.
A = long horizontal platform underneath both machines
B = left main bulky pump body below the vertical nozzle
C = large elongated right motor body
D = thin central spindle bridging the two big bodies
E = small external pipe stub projecting left out of the pump
F = highest outlet on top of the left body
X = cannot tell.
Depth coordinates in cm, x increases from left to right, z height above platform. """


def regions(data):
    frames=p.capture(io.BytesIO(data))
    q=np.vstack([f[2] for f in frames])
    ids=p.fusion.split(q)[0]
    bounds={k:np.rint(np.percentile(q[ids==i][:,[0,2]],[1,99],axis=0)*100).astype(int)
            for i,k in enumerate(PARTS,1)}
    boxes={k:f"x={a}..{c}, z={b}..{d}" for k,((a,b),(c,d)) in bounds.items()}
    context=" All regions: "+" | ".join(sorted(boxes.values()))
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        start=0
        for row,_,cloud,_,_ in frames:
            view=row["station"]
            name=next(n for n in z.namelist() if n.split("/")[-1]==view+".npz")
            with np.load(io.BytesIO(z.read(name)),allow_pickle=False) as a:
                rgb=a["d455_image"].reshape(480,640,3)
                xyz=a["d455_points"].astype(float)
                uv=p.project(xyz,a["K"])
            r,g,b=rgb[uv[:,1],uv[:,0]].T.astype(float)
            uv=uv[(g>.51*r)&(r>1.3*g)&(g>1.15*b)&(b>.22*g)&(xyz[:,0]<3.6)]
            local=ids[start:start+len(cloud)]
            start+=len(cloud)
            for i,k in enumerate(PARTS,1):
                pixels=np.unique(uv[local==i],axis=0)
                if len(pixels)<100:
                    continue
                x,y=pixels.T
                image=rgb.copy()
                image[y,x]=[255,0,180]
                question=QUESTION+context+". Selected magenta region: "+boxes[k]+". Answer letter:"
                yield view,k,len(x),p.png(image),question


def predict(image,question,seed):
    prompt="<|im_start|>user\n[img-0] "+question+"<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    body=dict(model=p.reader.MODEL,stream=False,raw=True,prompt=prompt,
              options=dict(seed=seed,num_ctx=4096,num_predict=24,temperature=.2),
              images=[base64.b64encode(image).decode()])
    raw=p.reader.api("generate",body)
    answer=raw.get("response","").strip()
    done=raw.get("done") and raw.get("done_reason")=="stop"
    label=dict(zip("ABCDEF",PARTS)).get(answer,"unknown") if done else "unknown"
    return dict(seed=seed,answer=answer,label=label,done=done)


def collect():
    model=next(m["digest"] for m in p.reader.api("tags")["models"] if m["name"]==p.reader.MODEL)
    for path in (MISSION,p.DEFAULT):
        data=path.read_bytes()
        dest=ROOT/p.sha(data)
        dest.mkdir(parents=True,exist_ok=True)
        log=dict(model=model,archive=dest.name,prompt=QUESTION,records={})
        for view,k,count,image,question in regions(data):
            key=view+"_"+k
            trials=[predict(image,question,s) for s in (13,61)]
            print(key,count,[t["answer"] for t in trials],flush=True)
            log["records"][key]=dict(sha=p.sha(image),question=question,trials=trials)
            p.save(dest/"relations.json",log)


if __name__=="__main__":
    p.reader.serve(collect)
