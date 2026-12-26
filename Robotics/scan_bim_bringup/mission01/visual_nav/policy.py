"""Discrete visual policy shared by offline replay and live simulation."""
import base64, json, math

MODEL = "qwen3-vl:4b"
ACTIONS = ("LEFT","RIGHT","FORWARD","INSPECT","STOP")
TASK = """You supervise a simulated quadruped searching for a visible pump assembly on a flat factory floor. Choose ONE next action from the current forward camera, lidar options and recent history. No map coordinates. A pump has a housing, pipe connection and drive on a shared base. Ignore tanks and distant duplicates. Never take stairs or ramps.
When no pump is visible, choose an open, unvisited aisle or turn to search.
LEFT rotates camera left, RIGHT rotates right. Align with the nearest pump assembly before advancing. FORWARD takes a short step on open floor only. INSPECT means hold for a close clear pump view with substantial machine in frame. STOP for danger or ambiguity. Do not infer flow direction or ID.
Return only a JSON object with fields visible (boolean about a pump), action (one offered string), cue (short visual reason). Use an offered action only. Keep cue under 160 characters."""

def validate(reply, allowed):
    if not isinstance(reply,dict) or set(reply)!={"action","visible","cue"}:
        raise ValueError("Unexpected response fields")
    if type(reply["visible"]) is not bool or not isinstance(reply["cue"],str) or not 1<=len(reply["cue"].strip())<=200:
        raise ValueError("Invalid visual evidence")
    a=reply["action"]
    if a not in ACTIONS or a not in allowed or (a=="INSPECT" and not reply["visible"]):
        raise ValueError("Unavailable action")
    return reply

def propose(api,image,context):
    import time
    started=time.monotonic()
    allowed=context["allowed"]
    schema=dict(type="object",additionalProperties=False,
        required=["visible","action","cue"],properties=dict(
            visible=dict(type="boolean"),action=dict(type="string",enum=list(allowed)),
            cue=dict(type="string",minLength=1,maxLength=160)))
    for attempt in range(2):
        content=TASK+"\nState: "+json.dumps(context)
        if attempt:
            content+="\nUse a short cue under ten words. STOP if uncertain."
        payload=dict(model=MODEL,stream=False,think=True,format=schema,
            options=dict(temperature=.25,num_ctx=12288,num_predict=6144+2048*attempt,seed=42+attempt),
            messages=[dict(role="user",content=content,images=[base64.b64encode(image).decode()])])
        raw=api("chat",payload)
        reason=raw.get("done_reason")
        info=f"attempt={attempt+1} reason={reason} tokens={raw.get('eval_count')}"
        if time.monotonic()-started>=240:
            raise RuntimeError("Late inference "+info)
        if reason=="stop" and raw.get("done",True) is True:
            try:
                reply=json.loads(raw["message"]["content"])
            except (KeyError,TypeError,json.JSONDecodeError):
                info+=" malformed JSON"
            else:
                return validate(reply,allowed)
        elif reason!="length":
            raise RuntimeError("Incomplete inference "+info)
        if attempt or time.monotonic()-started>=180:
            raise RuntimeError("Incomplete inference "+info)
        print("VLM RETRY stationary",info,flush=True)

