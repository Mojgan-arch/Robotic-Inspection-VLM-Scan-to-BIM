"""Render a self-contained descriptive report with paired controls."""
import sys,json,statistics,copy
from experiment import OUT,V,ROOT
from score import score,read
from readiness import run
sys.path.insert(0,str(ROOT/"src/scan_bim/task_planning"))
from planner import branch


def gate_replay(ref,use_memory):
    accepted=set()
    trace=[]
    for r in read(V/"visual_reasoning/review.json"):
        if not use_memory:
            r["prior"]["landmarks"]=[]
            r["review"]["expected_x"]=None
        stage=branch(r,accepted)
        trace.append(stage)
        if use_memory and stage in ("COMPARE","INSPECT"):
            accepted.add(r["view"])
    return dict(trace=trace,correct=sum(s==["SEARCH","COMPARE","INSPECT"][y] for s,y in zip(trace,ref.values())))


def secondary(ref):
    rows=[json.loads(s) for s in (OUT/"projection.jsonl").read_text().splitlines()]
    pairs={(r["view"],r["arm"]):r for r in rows}
    keys=("control","projected")
    if len(pairs)!=len(rows) or set(pairs)!={(v,k) for k in keys for v in ref}:
        raise ValueError("Incomplete secondary replay")
    if any(pairs[v,"control"]["sha256"]!=pairs[v,"projected"]["sha256"] for v in ref):
        raise ValueError("Unpaired image")
    return {k:[pairs[v,k]["code"] for v in ref] for k in keys}


def build():
    d=score()
    ref=d["reference"]
    d["readiness"]=run()
    d["spatial_control"]=secondary(ref)
    d["branch_replay"]={k:gate_replay(ref,k=="with") for k in ["without","with"]}
    d["camera_means"]={a:{k:statistics.mean(row[a][k] for row in d["cameras"])
        for k in ["visible","novel_deg","score"]} for a in ["geometry","model","fixed"]}
    (OUT/"results.json").write_text(json.dumps(d,indent=2))
    names=["Image","Image + memory","Image + reasoning guide","Image + both"]
    def tr(items):
        return "<tr>"+"".join(f"<td>{x}</td>" for x in items)+"</tr>"
    def table(labels,rows):
        return "<table><thead>"+tr(labels)+"</thead><tbody>"+"".join(tr(r) for r in rows)+"</tbody></table>"
    primary=table(["Input","Visibility","Exact stage","Start","A","B","C"],
        [[name,str(a["visibility"])+"/4",str(a["correct"])+"/4",*a["codes"]] for name,a in zip(names,d["arms"].values())])
    second=table(["Exploratory","Matches","Start","A","B","C"],[[name,str(sum(x==y for x,y in zip(codes,ref.values())))+"/4",*codes]
        for name,codes in d["spatial_control"].items()])
    gate=table(["Policy","Start","A","B","C"],[[name,*r["trace"]] for name,r in d["branch_replay"].items()])
    cameras=table(["Selection","Visibility","Novelty","Score"],[[k,f'{r["visible"]:.1%}',f'{r["novel_deg"]:.1f}°',f'{r["score"]:.3f}'] for k,r in d["camera_means"].items()])
    state=d["readiness"]
    details=", ".join(state["missing_support"]) or "none"
    page=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Mission 01 · Ablation study</title><style>
    body{{font:16px/1.5 system-ui;color:#12383a;background:#edf2ef;max-width:980px;margin:auto;padding:4vw}}
    section{{padding:22px;background:white;border-radius:16px;margin:18px 0;overflow:auto}}
    small,b{{color:#106757}}h1{{font-size:clamp(34px,5vw,56px);letter-spacing:-.05em;margin:10px 0}}h2{{margin:0}}
    table{{width:100%;border-collapse:collapse;font-size:14px}}td{{padding:10px;border-bottom:1px solid #dfe8e4}}
    thead{{background:#154744;color:white}}aside{{padding:15px;background:#ffe5ad;border-radius:10px}}
    </style><small>GO2 / MISSION 01 · QWEN3-VL 4B · OFFLINE</small><h1>What changed the decision?</h1>
    <aside>One recorded route · four correlated frames · descriptive results only. Reference sequence 0, 1, 2, 2 is a provisional review rubric.</aside>
    <section><h2>01 · Paired model calls</h2><p>0 absent · 1 new candidate · 2 repeat candidate · 3 uncertain</p>{primary}
    <p>Memory and guidance changed exact agreement by {d["effects_pp"]["memory_off_reason"]:+.0f} and {d["effects_pp"]["guide_off_memory"]:+.0f} percentage points respectively. No timed speed comparison due to caching.</p></section>
    <section><h2>02 · Exploratory projection cue</h2><p>Follow-up after seeing the primary results. Both prompts include the guide and memory. Only the projected horizontal coordinate changes.</p>{second}</section>
    <section><h2>03 · Hierarchical gate</h2><p>Replay the same recorded observations with and without association memory.</p>{gate}
    <p>Raw suggested intents agreed with the stage rubric on {d["hierarchy"]["raw_matches"]}/4. The raw action vocabulary lacks COMPARE. Rule compliance does not establish model accuracy.</p></section>
    <section><h2>04 · Fusion and component support</h2><p>Mean 3 cm voxel IoU changed from {statistics.mean(d["fusion"]["before"]):.2%} to {statistics.mean(d["fusion"]["after"]):.2%} over three view pairs.</p>
    <p>Any single compatible box supports {len(d["screen"]["single_any"])}/6 parts. Requiring two views plus geometric overlap supports {len(d["screen"]["joint"])}/6.</p>
    {table(["Box threshold","Supported"],[[k,len(v)] for k,v in d["sensitivity"].items()])}</section>
    <section><h2>05 · Inspection viewpoints</h2><p>Three target components. Visibility is a projection of known geometry. The geometry selector maximizes the score by design.</p>{cameras}</section>
    <section><h2>06 · Evidence gates</h2><p>Missing support · {details}</p><p>Identity verified · {state["identity_verified"]} / Pending component reviews · {len(state["pending_verification"])} / Complete · {state["complete"]}</p></section></html>"""
    (OUT/"index.html").write_text(page,encoding="utf8")
    print(d["spatial_control"],d["branch_replay"],d["camera_means"])


if __name__=="__main__":
    build()
