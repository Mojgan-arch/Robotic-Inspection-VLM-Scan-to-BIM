"""Matched close-up control with the same pooled boundaries as the full-scene pass."""
from relations import regions
from probe import p, ROOT, PARTS, MISSION, np, infer, PROMPT
import zlib


def zoom(image):
    raw=np.frombuffer(zlib.decompress(image[41:]),np.uint8).reshape(480,1921)
    if raw[:,0].any():
        raise ValueError("Unexpected filter")
    rgb=raw[:,1:].reshape(480,640,3)
    y,x=np.where((rgb==[255,0,180]).all(2))
    tile=rgb[max(0,y.min()-130):y.max()+131,max(0,x.min()-130):x.max()+131]
    if max(tile.shape[:2])<420:
        tile=tile.repeat(2,0).repeat(2,1)
    return p.png(tile)


def collect():
    model=next(m["digest"] for m in p.reader.api("tags")["models"] if m["name"]==p.reader.MODEL)
    for path in (MISSION,p.DEFAULT):
        data=path.read_bytes()
        dest=ROOT/p.sha(data)
        dest.mkdir(parents=True,exist_ok=True)
        log=dict(model=model,archive=dest.name,prompt=PROMPT,records={})
        for view,k,count,image,question in regions(data):
            key=view+"_"+k
            tile=zoom(image)
            trials=[infer(tile,s) for s in (13,61)]
            print(key,[t["answer"] for t in trials],flush=True)
            log["records"][key]=dict(sha=p.sha(tile),trials=trials)
            p.save(dest/"close.json",log)


if __name__=="__main__":
    p.reader.serve(collect)
