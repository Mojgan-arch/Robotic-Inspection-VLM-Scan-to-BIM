import csv
import json
from collections import Counter
from sample import KEYS, OUT, SRC, SEEDS, load
from policy import decide, metrics, outcome, ratio, summarize

LABELS=[f"P-0{i}" for i in range(1,5)]


def trials():
    rows={}
    for key in KEYS:
        _,record=load(key)
        meta=record["input"]
        mode,view=key.split("_")
        if (mode,int(view))!=(meta["mode"],meta["view"]):
            raise ValueError("Invalid provenance")
        results=[record["result"]]
        for seed in SEEDS:
            repeat=json.loads((OUT/f"{key}_{seed}.json").read_bytes())
            if (repeat["config"]!=dict(seed=seed,temperature=.4,num_predict=1024)
                or any(repeat[k]!=meta[k] for k in ("sha","digest"))):
                raise ValueError("Mismatched repeat")
            results.append(repeat["result"])
        source="wall" if mode=="wall" else "camera_"+view
        rows[key]=(results,source,meta["sha"])
    return rows


def expected(key):
    mode,view=key.split("_")
    return LABELS[int(view)//2] if mode in ("original","reduced") else None


def measure(rows,cases,minimum):
    votes={k:summarize(*x,minimum) for k,x in rows.items()}
    for key,v in votes.items():
        v["expected"]=expected(key)
        v["unsupported"]=[i for i,x in enumerate(v["states"]) if x.startswith("P-") and x!=v["expected"]]
    pairs=[(x["expected"],x["tag"]) for x in votes.values()]
    accepted=sum(p is not None for t,p in pairs)
    wrong=sum(p is not None and t!=p for t,p in pairs)
    checks=[]
    for c in cases:
        action=decide(votes[c["a"]],votes.get(c["b"]),c["target"])
        checks.append(dict(group=c["group"],a=c["a"],b=c["b"],target=c["target"],
                           expected=c["expected"],action=action,passed=action==c["expected"]))
    return dict(threshold=minimum,accepted=accepted,coverage=accepted/len(pairs),
        selective_error=ratio(wrong,accepted),wrong=wrong,
        correct_readable=sum(t==p and t is not None for t,p in pairs),
        per_asset={t:metrics(pairs,t) for t in LABELS},
        false_matches=sum(c["action"]=="TAG_MATCH" and not c["passed"] for c in checks),
        passed=sum(c["passed"] for c in checks),decisions=dict(Counter(c["action"] for c in checks)),
        votes=votes,checks=checks)


def run():
    rows=trials()
    with (SRC/"cases.csv").open() as f:
        cases=list(csv.DictReader(f))
    if len(cases)!=40 or any(c["b"] and c["b"] not in rows for c in cases):
        raise ValueError("Unexpected cases")
    runs=[measure(rows,cases,m) for m in (1,2,3)]
    primary=runs[1]
    protocols={}
    for name,indices in (("archived",[0]),("new",[1,2])):
        outcomes=[(expected(k),outcome(x[0][i])) for k,x in rows.items() for i in indices]
        protocols[name]=dict(n=len(outcomes),errors=sum(p=="ERROR" for _,p in outcomes),
            invalid=sum(p=="INVALID" for _,p in outcomes),unknown=sum(p=="UNKNOWN" for _,p in outcomes),
            unsupported=sum(p.startswith("P-") and p!=t for t,p in outcomes),
            exact=sum(p==t for t,p in outcomes),readable=sum(t is not None for t,p in outcomes))
    from stress import stress
    result=dict(protocols=protocols,primary_threshold=2,runs=runs,synthetic=stress())
    (OUT/"results.json").write_text(json.dumps(result,indent=2))
    for name,items in [("decisions",primary["checks"]),("observations",[dict(key=k,**v) for k,v in primary["votes"].items()])]:
        with (OUT/(name+".csv")).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=items[0])
            writer.writeheader()
            writer.writerows(items)
    print(protocols)
    print([{k:v for k,v in r.items() if k not in ("per_asset","votes","checks")} for r in runs])
    from report import render
    render(result)


if __name__=="__main__":
    run()
