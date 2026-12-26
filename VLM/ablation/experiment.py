"""Matched offline inference. This module never opens the scoring labels."""
import base64, hashlib, json, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
V=ROOT/"outputs/vlm"
OUT=V/"ablation"
sys.path.insert(0,str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/visual_nav"))
from local_nav import api
from policy import MODEL

ARMS=["image","memory","reason","both"]
TASK="""Classify the current foreground industrial pump assembly for an inspection mission.
Return one digit: 0 no foreground pump, 1 visible candidate without a prior match,
2 visible candidate matching a remembered pump, 3 uncertain or conflicting evidence.
A previous match needs evidence from memory. Never assume a specific asset ID."""
GUIDE="""Check housing, drive, shared base and pipe relationships. Distinguish tanks or pipes alone.
Check current visual evidence before considering any earlier observation. Treat memory as fallible."""


def payload(image,prior,arm):
    if arm not in ARMS:
        raise ValueError(arm)
    text=TASK
    if arm in ("reason","both"):
        text+="\n"+GUIDE
    if arm in ("memory","both"):
        text+="\nPrior spatial observations: "+json.dumps(prior,sort_keys=True)
    prompt="<|im_start|>user\n[img-0] "+text+"\nOutput only one digit.<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    return dict(model=MODEL,stream=False,raw=True,prompt=prompt,images=[base64.b64encode(image).decode()],
                options=dict(temperature=0,num_ctx=4096,num_predict=12,seed=42,stop=["\n"]))


def run():
    OUT.mkdir(exist_ok=True,parents=True)
    rows=json.loads((V/"visual_reasoning/review.json").read_text())
    seen=[]
    with (OUT/"calls.jsonl").open("w") as log:
        for i,row in enumerate(rows):
            prior=row["prior"]
            if prior["prior_views"]!=seen or any(set(g["views"])-set(seen) for g in prior["landmarks"]):
                raise ValueError("Noncausal memory")
            image=(ROOT/row["image"]).read_bytes()
            if hashlib.sha256(image).hexdigest()!=row["sha256"]:
                raise ValueError("Image mismatch")
            seen.append(row["view"])
            for arm in ARMS[i:]+ARMS[:i]:
                body=payload(image,prior,arm)
                start=time.monotonic()
                raw=api("generate",body)
                answer=raw.get("response","").strip()
                ok=raw.get("done") is True and raw.get("done_reason")=="stop" and answer in list("0123")
                record=dict(view=row["view"],arm=arm,sha256=row["sha256"],model=MODEL,
                    code=int(answer) if ok else None,finish=raw.get("done_reason"),
                    tokens=raw.get("prompt_eval_count"),seconds=round(time.monotonic()-start,3),
                    prompt_hash=hashlib.sha256(body["prompt"].encode()).hexdigest())
                print(record["view"],arm,record["code"],record["tokens"],record["seconds"],flush=True)
                print(json.dumps(record),file=log,flush=True)


if __name__=="__main__":
    run()
