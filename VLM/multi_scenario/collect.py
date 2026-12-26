"""Blind offline inference from previously captured Gazebo camera frames."""
import hashlib, json, sys, zipfile, zlib
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/"outputs/vlm/multi_scenario"
SOURCE = Path.home()/"Downloads/Telegram Desktop"
sys.path.insert(0,str(ROOT/"src/scan_bim/active_perception"))
from acquire import isolate, png
from reader import MODEL, read, serve, api


def inputs():
    src = SOURCE/"plate_views_1797901918708545159.npz"
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    if digest!="618b696093a61c649ba0b12f4673c9672867d25707453b2f527222800e774115":
        raise ValueError("Unexpected camera session")
    with np.load(src,allow_pickle=False) as data:
        views=[data[f"view{i}"] for i in range(8)]
    if len({hashlib.sha256(v.tobytes()).digest() for v in views})!=8:
        raise ValueError("Repeated source frame")
    for mode in ("original","partial","reduced"):
        for i,v in enumerate(views):
            if mode!="original" and i%2: continue
            crop=isolate(v)
            if crop is None: raise ValueError("Missing ROI")
            if mode!="original":
                w,h=np.frombuffer(crop[16:24],dtype=">u4").astype(int)
                rows=np.frombuffer(zlib.decompress(crop[41:]),np.uint8).reshape(h,1+3*w)
                if rows[:,0].any(): raise ValueError("Unexpected PNG filter")
                rgb=rows[:,1:].reshape(h,w,3)
                crop=png(rgb[:,:w//2] if mode=="partial" else rgb[::4,::4])
            yield mode,i,crop
    with zipfile.ZipFile(SOURCE/"onboard.zip") as z:
        wall=z.read("choice_07.png")
        if hashlib.sha256(wall).hexdigest()!="d2e8ccc37f04922a957eb7a69e0f6b2aa92a30ef51b1fe98e350e3a8bc20206f":
            raise ValueError("Unexpected wall image")
        yield "wall",7,wall


def collect():
    OUT.mkdir(exist_ok=True,parents=True)
    tag=next(m for m in api("tags")["models"] if m["name"]==MODEL)
    for mode,i,image in inputs():
        key=f"{mode}_{i}"
        path=OUT/(key+".json")
        meta=dict(mode=mode,view=i,sha=hashlib.sha256(image).hexdigest(),model=MODEL,digest=tag["digest"])
        if path.exists() and json.loads(path.read_bytes()).get("input")==meta: continue
        (OUT/(key+".png")).write_bytes(image)
        try:
            result=read(image)
        except (RuntimeError, ValueError,KeyError,OSError) as exc:
            result=dict(tag=None,error=str(exc))
        print(key,result,flush=True)
        path.write_text(json.dumps(dict(input=meta,result=result),indent=2))


if __name__=="__main__":
    serve(collect)
