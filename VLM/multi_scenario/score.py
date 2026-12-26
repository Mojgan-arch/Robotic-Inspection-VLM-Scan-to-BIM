"""Score only completed predictions. Scene labels are isolated here."""
import csv, html, json, statistics
from collect import OUT, inputs, hashlib


def decide(a,b,target):
    if not a or not b or a.get("error") or b.get("error") or a["sha"]==b["sha"] or not a["tag"] or not b["tag"]:
        return "REINSPECT"
    if a["tag"]!=b["tag"]:
        return "HUMAN_REVIEW"
    return "TAG_MATCH" if a["tag"]==target else "OTHER_ASSET"


def score():
    data={}
    for mode,i,pixels in inputs():
        key=f"{mode}_{i}"
        record=json.loads((OUT/(key+".json")).read_bytes())
        meta=record["input"]
        if meta["sha"]!=hashlib.sha256(pixels).hexdigest() or (meta["mode"],meta["view"])!=(mode,i):
            raise ValueError(key)
        expected=f"P-0{i//2+1}" if mode in ("original","reduced") else None
        r=record["result"]
        data[key]=dict(**meta,**r,expected=expected,correct="error" not in r and r["tag"]==expected)
    if len({r["digest"] for r in data.values()})!=1:
        raise ValueError("Mixed models")
    checks=[]
    def case(group,a,b,target,expected):
        actual=decide(data[a],data.get(b),target)
        checks.append(dict(group=group,a=a,b=b,target=target,expected=expected,actual=actual,passed=actual==expected))
    for j in range(4):
        a,b=f"original_{2*j}",f"original_{2*j+1}"
        label=f"P-0{j+1}"
        for t in range(4):
            case("target" if j==t else "wrong asset",a,b,f"P-0{t+1}","TAG_MATCH" if j==t else "OTHER_ASSET")
        case("partial",f"partial_{2*j}",b,label,"REINSPECT")
        case("reduced",f"reduced_{2*j}",b,label,"TAG_MATCH")
        case("wall","wall_7",b,label,"REINSPECT")
        case("conflict",a,f"original_{(2*j+2)%8}",label,"HUMAN_REVIEW")
        case("duplicate",a,a,label,"REINSPECT")
        case("missing",a,None,label,"REINSPECT")
    counts={}
    for k in dict.fromkeys(x["group"] for x in checks):
        group=[x for x in checks if x["group"]==k]
        counts[k]=[sum(x["passed"] for x in group),len(group)]
    metrics={}
    for mode in ("original","reduced","partial","wall"):
        group=[r for r in data.values() if r["mode"]==mode]
        metrics[mode]=[sum(r["correct"] for r in group),len(group)]
    times=[x["seconds"] for x in data.values() if "seconds" in x]
    summary=dict(explicit_unknown=sum(r.get("raw")=="UNKNOWN" for r in data.values() if r["expected"] is None),vision=metrics,policy=counts,errors=sum("error" in x for x in data.values()),
                 median_seconds=statistics.median(times) if times else None,
                 false_matches=sum(x["actual"]=="TAG_MATCH" and x["expected"]!="TAG_MATCH" for x in checks))
    print(summary)
    (OUT/"results.json").write_text(json.dumps(dict(summary=summary,inputs=data,checks=checks),indent=2))
    with (OUT/"cases.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=checks[0])
        writer.writeheader()
        writer.writerows(checks)
    render(data,checks,summary)


def render(data,checks,s):
    page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Go2 | Multi-scenario validation</title><style>
body{max-width:1020px;margin:auto;padding:4%;font:16px/1.5 system-ui;color:#17283b;background:#f4f6f7}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
article{background:white;padding:14px;border-top:4px solid #08786d}article.bad{border-color:#b83213}
img{width:100%;height:104px;object-fit:contain;background:#182433}small{color:#485968}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:7px;border-bottom:1px solid #ccd5da}
</style><small>GO2 / OFFLINE EVALUATION / QWEN3-VL 4B</small>
<h1>Can the model identify the requested pump?</h1>
<p>Eight recorded views of four simulated assets, eight derived inputs and one onboard wall image.
The reader receives images without target IDs. Partial plates and the wall require abstention. Only P followed by a hyphen and two digits passes the parser. Raw fragments count as rejected IDs.</p>"""
    for mode,(ok,n) in s["vision"].items():
        page+=f"<h2>{mode.title()} · {ok}/{n} correct</h2><section>"
        for key,r in data.items():
            if r["mode"]!=mode: continue
            value=html.escape(str(r.get("error") or r["tag"] or ("No valid ID · raw "+repr(r.get("raw")))))
            page+=f"""<article class="{'ok' if r['correct'] else 'bad'}"><img src="{key}.png" alt="{key}">
            <small>{key} · expected {r['expected'] or 'No ID'}</small><br><b>{value}</b></article>"""
        page+="</section>"
    page+=f"<p>Explicit UNKNOWN on negative inputs {s['explicit_unknown']}/5. Model qwen3-vl:4b. Median seconds per response {s['median_seconds']}.</p>"
    page+="<h2>Decision checks</h2><p>40 combinations reuse the same observations. These are policy tests, not independent missions.</p><table><tr><th>Scenario</th><th>Expected outcome obtained</th></tr>"
    for k,(ok,n) in s["policy"].items():
        page+=f"<tr><td>{k}</td><td>{ok}/{n}</td></tr>"
    page+="</table><h2>Exceptions</h2>"
    exceptions=[x for x in checks if not x["passed"]]
    if not exceptions:
        page+="<p>All policy checks returned the expected action. Check reader errors separately.</p>"
    for x in exceptions:
        page+=html.escape(f"{x['a']} + {x['b']} for {x['target']} expected {x['expected']}, observed {x['actual']}")+"<br>"
    page+=f"""<p>False matches {s['false_matches']} · Inference errors {s['errors']}</p>
    <p>TAG_MATCH concerns identity only. Navigation, component coverage and mechanical condition are outside this test.</p>
    <a href="cases.csv">Decision details</a> · <a href="results.json">Full results</a>"""
    (OUT/"index.html").write_text(page,encoding="utf-8")


if __name__=="__main__":
    score()
