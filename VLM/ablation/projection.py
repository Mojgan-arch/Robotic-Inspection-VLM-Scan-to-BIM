"""Exploratory spatial cue replay after primary trial. No scoring inputs."""
import json, time, hashlib
from experiment import OUT,V,MODEL,api,payload,ROOT


def run():
    rows=json.loads((V/"visual_reasoning/review.json").read_text())
    seen=[]
    with (OUT/"projection.jsonl").open("w") as log:
        for r in rows:
            if r["prior"]["prior_views"]!=seen:
                raise ValueError("Noncausal input")
            seen.append(r["view"])
            image=(ROOT/r["image"]).read_bytes()
            if hashlib.sha256(image).hexdigest()!=r["sha256"]:
                raise ValueError("Image mismatch")
            for arm in ["control","projected"]:
                body=payload(image,r["prior"],"both")
                x=r["review"]["expected_x"] if arm=="projected" else None
                cue=f"Prior casing projection x on a 0 to 1000 image scale: {x}. Compare the visible assembly with this location if available. A compatible prior can support a repeat candidate, not an asset ID."
                body["prompt"]=body["prompt"].replace("Output only one digit.",cue+" Output only one digit.")
                start=time.monotonic()
                raw=api("generate",body)
                answer=raw.get("response","").strip()
                ok=raw.get("done") is True and raw.get("done_reason")=="stop" and answer in list("0123")
                record=dict(view=r["view"],arm=arm,model=MODEL,sha256=r["sha256"],x=x,
                            code=int(answer) if ok else None,seconds=round(time.monotonic()-start,3))
                print(record["view"],arm,x,record["code"],flush=True)
                print(json.dumps(record),file=log,flush=True)


if __name__=="__main__":
    run()
