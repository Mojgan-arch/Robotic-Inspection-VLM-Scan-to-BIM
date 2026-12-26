"""Read-only, causal reasoning over the recorded pump-hall episode."""
import hashlib, json, base64, sys, time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"spatial_memory"))
from memory import ROOT, OUT as SOURCE, context
sys.path.insert(0,str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/visual_nav"))
from local_nav import api
from policy import MODEL

OUT=ROOT/"outputs/vlm/visual_reasoning"
PROMPT="""Review the current Go2 image for a foreground industrial pump assembly.
Prior memory is fallible. Use only visible evidence for the current observation.
Distinguish a housing and drive on a shared base from tanks, pipes and distant machines.
Report visibility, approximate horizontal center x (integer 0 left to 1000 right, 0 if absent),
a concrete spatial relationship, a competing interpretation and what detail distinguishes it,
one missing piece of evidence, and a useful next visual check. Use short English phrases.
Do not infer asset number, flow, condition or safe paths. No robot commands.
Use SEARCH when absent, INSPECT when visible and CLARIFY when uncertain."""
FIELDS={"visibility":{"type":"string","enum":["visible","absent","uncertain"]},
        "center_x":{"type":"integer","minimum":0,"maximum":1000},
        "intent":{"type":"string","enum":["SEARCH","INSPECT","CLARIFY"]}}
for k in ("relation","alternative","missing","next_check"):
    FIELDS[k]={"type":"string","minLength":1,"maxLength":240}


def observe(image,prior,infer=api):
    schema=dict(type="object",properties=FIELDS,required=list(FIELDS),additionalProperties=False)
    prompt=PROMPT+"\nEarlier observations: "+json.dumps(prior)
    for i in range(2):
        payload=dict(model=MODEL,stream=False,think=True,format=schema,
            options=dict(temperature=.2,num_ctx=12288,num_predict=6144+2048*i,seed=42+i),
            messages=[dict(role="user",content=prompt,images=[base64.b64encode(image).decode()])])
        raw=infer("chat",payload)
        if raw.get("done_reason")=="length":
            continue
        if raw.get("done_reason")!="stop" or raw.get("done") is not True:
            raise RuntimeError("Incomplete observation")
        d=json.loads(raw["message"]["content"])
        if set(d)!=set(FIELDS) or type(d["center_x"]) is not int or not 0<=d["center_x"]<=1000:
            raise ValueError("Invalid observation")
        for key,field in FIELDS.items():
            if key!="center_x" and (not isinstance(d[key],str) or not 0<len(d[key].strip())<=240
                    or ("enum" in field and d[key] not in field["enum"])):
                raise ValueError(key)
        return d
    raise RuntimeError("Observation truncated twice")


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    m=json.loads((SOURCE/"memory.json").read_text())
    for v in m["views"]:
        t=v["stamp_ns"]
        pose=next((r[1:] for r in reversed(m["track"]) if r[0]<t),[19.85,18.2,3.14159265])
        prior=context(m,t,*pose,["LEFT","FORWARD","RIGHT"])
        image=(ROOT/v["image"]).read_bytes()
        if hashlib.sha256(image).hexdigest()!=v["sha256"]:
            raise ValueError("Changed image")
        start=time.monotonic()
        result=observe(image,prior)
        record=dict(view=v["id"],model=MODEL,prior=prior,observation=result,
                    sha256=v["sha256"],seconds=round(time.monotonic()-start,2))
        (OUT/(v["id"]+".json")).write_text(json.dumps(record,indent=2))
        print(v["id"],result,flush=True)


if __name__=="__main__":
    run()
