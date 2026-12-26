"""Evidence reconciliation and portable reporting."""
import base64, json
from html import escape
from itertools import combinations
import numpy as np
from onboard_io import consensus, fusion
import hierarchy, inspect_plan, automated


def detect(rgb, model):
    """Keep localizations exploratory and independent from the identity vote."""
    text = dict(type="string")
    box = dict(type="array",items=dict(type="integer",minimum=0,maximum=1000),minItems=4,maxItems=4)
    def schema(**fields):
        return dict(type="object",properties=fields,required=list(fields),additionalProperties=False)
    part = schema(name=text,evidence=text,bbox_2d=box)
    prompt = ("<|im_start|>user\n[img-0] "+automated.PROMPT+
              "\nKeep each description under twelve words.<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
    raw = model("generate",dict(model=automated.MODEL,stream=False,raw=True,prompt=prompt,
                format=schema(machine=text,evidence=text,parts=dict(type="array",items=part,maxItems=7)),
                options=dict(temperature=0,num_ctx=12288,num_predict=1200,seed=42),
                images=[base64.b64encode(rgb).decode()]))
    if not raw.get("done") or raw.get("done_reason")!="stop":
        return dict(error="Incomplete detection")
    try:
        return automated.validate(json.loads(raw["response"]))
    except (ValueError,TypeError,KeyError):
        return dict(error="Invalid detection")


def reconcile(a, plan):
    rows = a["frames"]
    pairs = [[x["station"], y["station"]] for x,y in combinations(rows,2)
             if x["votes"]["sha"] != y["votes"]["sha"] and consensus([x,y])=="TAG_MATCH"]
    gaps = [k for k in fusion.NAMES[1:] if a["vlm"].get(k)!="VISIBLE"
            or not a["support"].get(k,{}).get("supported")]
    flags = []
    if any(r["votes"]["conflict"] or any(s.startswith("P-") and s!="P-01"
           for s in r["votes"]["states"]) for r in rows):
        flags.append("Conflicting plate readings")
    if "HUMAN_REVIEW" in (a["visual_disposition"],a["vlm"]["action"]):
        flags.append("Manual review requested")
    review = bool(flags)
    if not pairs:
        flags.append("No independent P-01 pair")
    if gaps:
        flags.append("Check " + ", ".join(gaps))
    if len(plan["candidate_views"])<2 or any(e["suggestion"]["task"]=="HOLD" for e in plan["events"]):
        flags.append("Resolve visual association or held task")
    if a["visual_disposition"]!="COMPLETE" or a["vlm"]["action"]!="COMPLETE":
        flags.append("Joint inspection withheld completion")
    decision = "HUMAN_REVIEW" if review else "REINSPECT" if flags else "COMPLETE"
    unmatched = [r["station"] for r in rows if r["tag"]!="P-01"]
    return dict(decision=decision,flags=flags,pairs=pairs,gaps=gaps,unconfirmed=unmatched)


def next_view(frames, result, a, model):
    if result["decision"]=="COMPLETE":
        return dict(request="Archive the visual record")
    if result["decision"]=="HUMAN_REVIEW":
        return dict(request="Resolve conflicting evidence with a reviewer")
    target = (result["gaps"] or ["base"])[0]
    points = np.vstack([f[2] for f in frames])
    mask = fusion.split(points)[0]==fusion.NAMES.index(target)
    eyes = [np.array(f[0]["local_eye"]) for f in frames]
    options = inspect_plan.rank(points,mask,eyes) if mask.any() else []
    request = "Document "+target if result["pairs"] else "Obtain a legible attached nameplate"
    index, status = inspect_plan.select(target,options,request,model)
    return dict(request=request,options=options,index=index,status=status)


def audit(a, plan):
    """Challenge the frozen decision with evidence removed or contradicted."""
    from copy import deepcopy
    cases = {}
    for key in fusion.NAMES[1:]:
        reduced = deepcopy(a)
        del reduced["support"][key]
        cases["without_"+key] = reconcile(reduced,plan)["decision"]
    reduced = deepcopy(a)
    for row in reduced["frames"][1:]:
        row["tag"] = None
    cases["single_plate"] = reconcile(reduced,plan)["decision"]
    conflict = deepcopy(a)
    conflict["frames"][0]["votes"]["conflict"] = True
    cases["plate_conflict"] = reconcile(conflict,plan)["decision"]
    if "COMPLETE" in cases.values() or cases["plate_conflict"]!="HUMAN_REVIEW":
        raise AssertionError("Evidence removal audit failed")
    return cases


def render(data, frames):
    a = data["assessment"]
    result = data["result"]
    calls = data["calls"]
    fresh = sum(not c["cached"] for c in calls)
    summary = [a["episode"], a["model"], f"{fresh} new and {len(calls)-fresh} cached responses",
               "Joint VLM proposal "+a["vlm"]["action"], "Matching pairs "+str(result["pairs"]),
               "Views without accepted P-01 evidence "+str(result["unconfirmed"]),
               *result["flags"], data["next"]["request"],
               f'{len(data["audit"])} simulated evidence faults withheld completion']
    if result["unconfirmed"] and "all views" in a["vlm"]["reason"].lower():
        summary.append("The joint narrative mentions all views. Only the listed plate pairs count.")
    for event in data["plan"]["events"]:
        if event["conflict"]:
            summary.append(f'{event["view"]} intent {event["raw"]} reconciled to {event["stage"]}')
    title = "Pump 01 | "+result["decision"]
    tables = [
        ["Station | OCR trials | Accepted ID | Entropy (bits) | Visual assessment | Task"],
        ["Component | Joint review | Median overlap | Passed grids | Supported"]]
    cards = []
    for frame,obs,event in zip(frames,data["observations"],data["plan"]["events"]):
        row,rgb,_,patch,_ = frame
        v = row["votes"]
        tables[0].append(" | ".join([row["station"],", ".join(v["states"]) if patch else "No crop",
                          v["tag"] or "Unconfirmed",f'{v["entropy_bits"]:.3f}' if patch else "-",
                          obs["observation"]["visibility"],event["suggestion"]["task"]]))
        images = "".join('<img alt="'+row["station"]+'" src="data:image/png;base64,'+
                         base64.b64encode(b).decode()+'">' for b in (rgb,patch) if b)
        d = data["detections"][row["station"]]
        caption = d.get("error") or d["machine"]+" / "+", ".join(p["name"] for p in d["parts"])
        detail = "<details><summary>View reasoning and proposed regions</summary>"
        for field in ("relation","alternative","missing","next_check"):
            detail += "<p><b>"+field.replace("_"," ").title()+"</b> "+escape(obs["observation"][field])+"</p>"
        for part in d.get("parts",[]):
            x,y,right,bottom = map(float,part["bbox_2d"])
            detail += "<details><summary>"+escape(part["name"])+"</summary>"
            detail += '<svg viewBox="0 0 640 480"><image width="640" height="480" href="data:image/png;base64,'
            detail += base64.b64encode(rgb).decode()+'"/>'
            detail += (f'<rect x="{.64*x}" y="{.48*y}" width="{.64*(right-x)}" '
                       f'height="{.48*(bottom-y)}" stroke="#fd4" stroke-width="4" fill="none"/></svg>')
            detail += escape(part["evidence"])+"</details>"
        cards.append("<article><b>"+row["station"]+"</b>"+images+"<p>Model candidates</p>"+escape(caption)
                     +detail+"</details></article>")
    for name,p in a["support"].items():
        tables[1].append(f'{name} | {a["vlm"][name]} | {p["median"]:.1%} | {p["passes"]}/64 | {p["supported"]}')
    note = "Simulated onboard visual coverage only. Arrival, mechanical condition and formal approval remain unverified."
    md = ["# "+title,"",note,"",*["- "+s for s in summary]]
    page = """<!doctype html><meta charset=utf-8><title>Go2 inspection</title>
<style>body{font:16px system-ui;color:#153245;max-width:1080px;margin:4% auto;padding:1em}
h1,b{color:#006958}section{display:flex;gap:12px}article{flex:1;min-width:0}
summary{cursor:pointer;color:#006958;padding:.5em 0}svg{width:100%}details{overflow-wrap:anywhere}
@media(max-width:720px){section{display:block}body{font-size:14px}table{display:block;overflow:auto}}
img{display:block;width:100%;margin:10px 0}table{width:100%;border-collapse:collapse;margin:2em 0}
td,th{text-align:left;padding:.6em;border-bottom:1px solid #ccdcdc}th{background:#e5f4f1}</style>"""
    page += "<h1>"+title+"</h1><p>"+note+"</p>"+"".join("<div>"+escape(s)+"</div>" for s in summary)
    page += "<section>"+"".join(cards)+"</section>"
    for table in tables:
        md.extend(["",table[0]," | ".join(["---"]*len(table[0].split("|"))),*table[1:]])
        page += "<table>"
        for i,line in enumerate(table):
            tag = "td" if i else "th"
            page += "<tr>"+"".join(f"<{tag}>{escape(s)}</{tag}>" for s in line.split(" | "))+"</tr>"
        page += "</table>"
    page += "<h3>Separate evaluations in this workspace</h3>"
    for folder in ("ablation","multi_scenario","reliability"):
        page += f'<a href="../../{folder}/index.html">{folder}</a> &nbsp; '
    return page,"\n".join(md)+"\n"


def finish(dest,a,observations,plan,model,frames):
    result = reconcile(a,plan)
    detections = {f[0]["station"]:detect(f[1],model) for f in frames}
    data = dict(archive_sha256=dest.name,model_digest=model.digest,assessment=a,detections=detections,
                observations=observations,plan=plan,provisional_graph=hierarchy.hierarchy(plan["events"]),
                result=result,next=next_view(frames,result,a,model),calls=model.calls,audit=audit(a,plan))
    page,md = render(data,frames)
    (dest/"report.json").write_text(json.dumps(data,indent=2,allow_nan=False),encoding="utf8")
    (dest/"REPORT.md").write_text(md,encoding="utf8")
    (dest/"report.html").write_text(page,encoding="utf8")
    print(md,dest/"report.html")

