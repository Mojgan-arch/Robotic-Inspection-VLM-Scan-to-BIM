"""Score frozen decisions separately from model inference."""
import json, csv, statistics as stats
from pathlib import Path
from experiment import OUT,V,ARMS,MODEL

HERE=Path(__file__).parent
def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def paired(rows,ref):
    by={(r["view"],r["arm"]):r for r in rows}
    keys={(v,a) for v in ref for a in ARMS}
    if len(rows)!=len(keys) or set(by)!=keys:
        raise ValueError("Incomplete or duplicated pairs")
    for v in ref:
        if len({by[v,a]["sha256"] for a in ARMS})!=1:
            raise ValueError("Unmatched input")
    results={}
    for arm in ARMS:
        codes=[by[v,arm]["code"] for v in ref]
        if any(c not in (0,1,2,3,None) for c in codes):
            raise ValueError("Unknown code")
        hits=[int(c==y) for c,y in zip(codes,ref.values())]
        visibility=sum(c in (0,1,2) and (c>0)==(y>0) for c,y in zip(codes,ref.values()))
        results[arm]=dict(codes=codes,hits=hits,correct=sum(hits),visibility=visibility,
            abstain=codes.count(3),invalid=codes.count(None),
            median_seconds=round(stats.median(by[v,arm]["seconds"] for v in ref),3))
    def delta(a,b):
        return 100*(results[a]["correct"]-results[b]["correct"])/len(ref)
    effects=dict(memory_off_reason=delta("memory","image"),memory_on_reason=delta("both","reason"),
                 guide_off_memory=delta("reason","image"),guide_on_memory=delta("both","memory"),
                 interaction=delta("both","reason")-delta("memory","image"))
    return results,effects


def screens(parts,threshold=.60,minimum=.30):
    def names(k,geom):
        return [p["name"] for p in parts if sum(s>=threshold for s in p["boxes"])>=k
                and (not geom or p["overlap"]>=minimum)]
    return dict(single_any=names(1,False),two_views=names(2,False),joint=names(2,True),
                leave_out={v:[p["name"] for p in parts if p["overlap"]>=minimum and
                    all(s>=threshold for j,s in enumerate(p["boxes"]) if j!=i)] for i,v in enumerate("ABC")})


def compare_views(parts):
    rows=[]
    for p in parts:
        if p["supported"]:
            continue
        options=p["options"]
        if p["index"] is None or not options or not p["fixed"]:
            raise ValueError("Missing selected view")
        row={"name":p["name"]}
        for k,c in [("geometry",options[0]),("model",options[p["index"]]),("fixed",p["fixed"])]:
            row[k]={field:c[field] for field in ("visible","novel_deg","score")}
        rows.append(row)
    return rows


def score():
    reference=read(HERE/"rubric.json")
    rows=[json.loads(line) for line in (OUT/"calls.jsonl").read_text().splitlines()]
    reviews=read(V/"visual_reasoning/review.json")
    plan=read(V/"task_planning/plan.json")
    inspection=read(V/"inspection/height_review.json")
    fusion=read(V/"mission01/fusion/fusion.json")
    hashes={r["view"]:r["sha256"] for r in reviews}
    if any(r["model"]!=MODEL or r["sha256"]!=hashes[r["view"]] for r in rows):
        raise ValueError("Mixed run")
    metrics,effects=paired(rows,reference)
    raw={r["view"]:r["observation"]["intent"] for r in reviews}
    stages={e["view"]:e["stage"] for e in plan["events"]}
    expected=["SEARCH","COMPARE","INSPECT"]
    matched=lambda actions:sum(actions[v]==expected[y] for v,y in reference.items())
    before,after=fusion["before_AB_AC_BC"],fusion["after_AB_AC_BC"]
    parts=inspection["parts"]
    screen=screens(parts)
    gaps=[p["name"] for p in parts if p["name"] not in screen["joint"]]
    result=dict(reference=reference,arms=metrics,effects_pp=effects,
        fusion=dict(before=before,after=after,mean_gain=stats.mean(after)-stats.mean(before)),
        hierarchy=dict(raw=raw,stages=stages,raw_matches=matched(raw),planned_matches=matched(stages)),
        screen=screen,sensitivity={str(t):screens(parts,t)["joint"] for t in (.55,.60,.65,.70)},
        cameras=compare_views(parts),gates=dict(missing_support=gaps,identity_verified=inspection["identity_verified"],
            complete=inspection["complete"],next_gate=inspection["next_gate"]))
    (OUT/"results.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    with (OUT/"paired.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["view","arm","code","reference","match","seconds"])
        for r in rows:
            y=reference[r["view"]]
            writer.writerow([r["view"],r["arm"],r["code"],y,int(r["code"]==y),r["seconds"]])
    return result


if __name__=="__main__":
    print(score())
