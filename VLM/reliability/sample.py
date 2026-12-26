"""Blind repeatability trials on the exact archived PNG inputs."""
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT/"outputs/vlm/multi_scenario"
OUT = SRC.parent/"reliability"
SEEDS = (71, 173)
KEYS = [f"original_{i}" for i in range(8)] + [f"{m}_{i}" for m in ("reduced","partial") for i in range(0,8,2)] + ["wall_7"]


def load(key):
    image = (SRC/(key+".png")).read_bytes()
    item = json.loads((SRC/(key+".json")).read_bytes())
    if hashlib.sha256(image).hexdigest()!=item["input"]["sha"]:
        raise ValueError(key)
    return image,item


def collect():
    sys.path.insert(0,str(ROOT/"src/scan_bim/active_perception"))
    from reader import read, serve, api, MODEL
    OUT.mkdir(exist_ok=True,parents=True)

    def run():
        digest=next(m["digest"] for m in api("tags")["models"] if m["name"]==MODEL)
        for key in KEYS:
            image,item=load(key)
            if item["input"]["digest"]!=digest:
                raise ValueError("Model changed")
            for seed in SEEDS:
                path=OUT/f"{key}_{seed}.json"
                config=dict(seed=seed,temperature=.4,num_predict=1024)
                row=dict(sha=item["input"]["sha"],digest=digest,config=config)
                if path.exists():
                    old=json.loads(path.read_bytes())
                    if any(old[k]!=v for k,v in row.items()):
                        raise ValueError("Mismatched cache")
                    continue
                def infer(endpoint,body):
                    body["options"].update(config)
                    r=api(endpoint,body)
                    row.update({k:r.get(k) for k in ("done_reason","eval_count","total_duration")})
                    return r
                start=time.monotonic()
                try:
                    row["result"]=read(image,infer)
                except (ValueError,RuntimeError,KeyError,TypeError) as e:
                    row["result"]=dict(error=str(e),tag=None)
                row["elapsed"]=time.monotonic()-start
                path.write_text(json.dumps(row,indent=2))
                print(key,seed,row["result"],flush=True)
    serve(run)


if __name__=="__main__":
    collect()
