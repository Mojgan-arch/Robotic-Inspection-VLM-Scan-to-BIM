"""Replay component evidence and render a portable inspection sheet."""
import math
from itertools import combinations
from probe import p, ROOT, OUT, PARTS, MISSION, json, base64
from relations import regions, QUESTION, np, io
from closeup import zoom, PROMPT
from topology import roles, qualify


def release(prior,parts):
    checks=prior.get("repeat_checks",[])
    if prior["decision"]=="HUMAN_REVIEW" or any(c["decision"]=="HUMAN_REVIEW" for c in checks):
        return "HUMAN_REVIEW"
    if (prior["decision"] not in ("COMPLETE","REINSPECT") or set(prior["reasons"])-{"Repeat coverage not verified"}
        or prior["identity_confirmed"] is not True or prior["before_repeat"]!="COMPLETE"
        or [c["seed"] for c in checks]!=[13,61,107]
        or any(c["proposal"]!="COMPLETE" or set(c["reasons"])-{"Incomplete visual or geometric coverage"} for c in checks)
        or set(parts)!=set(PARTS) or not all(v["verified"] for v in parts.values())):
        return "REINSPECT"
    return "COMPLETE"


def evaluate(path):
    data=path.read_bytes()
    digest=p.sha(data)
    dest=ROOT/digest
    log=json.loads((dest/"relations.json").read_bytes())
    close=json.loads((dest/"close.json").read_bytes())
    if close["model"]!=log["model"] or close["archive"]!=digest or close["prompt"]!=PROMPT:
        raise ValueError("Close-up provenance mismatch")
    identity=json.loads((OUT/digest/"decision.json").read_bytes())
    baseline=json.loads((p.OUT/digest/"report.json").read_bytes())
    if (log["archive"]!=digest or log["prompt"]!=QUESTION or
        any(x["archive_sha256"]!=digest or x["model_digest"]!=log["model"] for x in (identity,baseline))):
        raise ValueError("Archive or model mismatch")
    if len(identity["rows"])!=3 or any(any(r[f]!=s[f] for f in ("camera","sha","station","stamp","episode","pedestal")) for r,s in zip(identity["rows"],baseline["assessment"]["frames"],strict=True)):
        raise ValueError("Frame mismatch")
    cameras={r["station"]:r["camera"] for r in identity["rows"]}
    parts={k:dict(views={}) for k in PARTS}
    cards={}
    for view,k,count,image,question in regions(data):
        key=view+"_"+k
        rec=log["records"][key]
        trials=rec["trials"]
        if rec["question"]!=question or rec["sha"]!=p.sha(image) or [t["seed"] for t in trials]!=[13,61]:
            raise ValueError("Measurement mismatch "+key)
        ok=all(t["done"] is True and t["label"]==k and t["answer"]=="ABCDEF"[PARTS.index(k)] for t in trials)
        parts[k]["views"][view]=dict(pixels=count,labels=[t["label"] for t in trials],match=ok)
        tile=zoom(image)
        crop=close["records"][key]
        votes=crop["trials"]
        if crop["sha"]!=p.sha(tile) or [t["seed"] for t in votes]!=[13,61]:
            raise ValueError("Wrong close-up")
        parts[k]["views"][view].update(close_match=all(t["label"]==t["answer"]==k for t in votes),
                                      close_labels=[t["label"] for t in votes])
        cards[key+"zoom"]=base64.b64encode(tile).decode()
        cards[key]=base64.b64encode(image).decode()
    frames=p.capture(io.BytesIO(data))
    clouds=[f[2] for f in frames]
    labels=np.split(p.fusion.split(np.vstack(clouds))[0],np.cumsum(list(map(len,clouds)))[:-1])
    q=np.vstack(clouds)
    layout=roles({k:q[np.concatenate(labels)==i] for i,k in enumerate(PARTS,1)})
    for i,(k,item) in enumerate(parts.items(),1):
        cells={f[0]["station"]:set(map(tuple,np.floor(f[2][ids==i]/.03).astype(int))) for f,ids in zip(frames,labels)}
        common={a+"+"+b:len(cells[a]&cells[b]) for a,b in combinations(cells,2)}
        item["common_voxels"]=common
        support=baseline["assessment"]["support"][k]
        def paired(field):
            good=[v for v,x in item["views"].items() if x[field]]
            return [[a,b] for a,b in combinations(good,2) if math.dist(cameras[a],cameras[b])>=.35 and common[a+"+"+b]>0]
        pairs=paired("match")
        near=paired("close_match")
        item.update(close_pairs=near,topology=layout.get(k),protocol_difference=bool(pairs)!=bool(near))
        item.update(pairs=pairs,shared_median=support["median"],supported=support["supported"],
                    verified=qualify(support["supported"],layout.get(k)==k,pairs,near))
    verdict=release(identity["result"],parts)
    report=dict(episode=identity["episode"],archive=digest,model=log["model"],parts=parts,
                prior=identity["result"]["decision"],identity=identity["result"]["identity_confirmed"],
                decision=verdict,formal_approval=False,
                cross_protocol_agreement=all(v["pairs"] and v["close_pairs"] for v in parts.values()))
    p.save(dest/"verification.json",report)
    render(dest,report,cards)
    print(report["episode"],verdict,{k:(v["pairs"],v["close_pairs"]) for k,v in parts.items()})


def render(dest,r,cards):
    html="""<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>بازرسی قطعات پمپ</title>
<style>body{margin:3% auto;max-width:1150px;background:#edf3f4;color:#163343;font:16px/1.9 Tahoma}
header,article{background:white;padding:18px;border-radius:14px;margin:12px}header{background:#123548;color:white}
section{display:flex;gap:12px}div{flex:1;min-width:0}img{width:100%;height:230px;object-fit:contain}
.pass{color:#006958}.fail{color:#ae3c17}code{display:inline-block;direction:ltr}
@media(max-width:700px){section{display:block}}</style>"""
    n=sum(v["verified"] for v in r["parts"].values())
    identity="تأیید شد" if r["identity"] else "تأیید نشد"
    html+=f'<header><code>{r["episode"]}</code><h1>Pump 01 · {r["decision"]}</h1>هویت پمپ {identity} · تأیید قطعات {n} از ۶ · نتیجه قبلی {r["prior"]}<br>مدل تصویر کامل و حدود مکانی ناحیهٔ صورتی را از ابر نقاط دریافت کرده است. زیر هر تصویر پاسخ دو اجرای مدل و تعداد پیکسل‌ها آمده است. برای هر قطعه یک روش با دو نمای معتبر و تأیید هندسی کافی است. این ارزیابی فقط پوشش تصویری شبیه‌ساز را می‌سنجد.</header>'
    for k,item in r["parts"].items():
        status="تأیید شد" if item["verified"] else "نیازمند بررسی"
        method=" + ".join(m for m,key in [("Full","pairs"),("Crop","close_pairs")] if item[key]) or "—"
        html+=f'<article><h2>{k} · {status}</h2>روش دارای دو نمای معتبر <code>{method}</code> · میانهٔ هم‌پوشانی هندسی {item["shared_median"]:.1%}<section dir="ltr">'
        for v,x in item["views"].items():
            labels=" / ".join(t if t in PARTS else "unknown" for t in x["labels"])
            style="pass" if x["match"] else "fail"
            close_labels=" / ".join(t if t in PARTS else "unknown" for t in x["close_labels"])
            style2="pass" if x["close_match"] else "fail"
            html+=f'<div class="{style}"><b>{v} · {x["pixels"]} px</b><img alt="{k}" src="data:image/png;base64,{cards[v+"_"+k]}">Full · {labels}<br><img alt="close" src="data:image/png;base64,{cards[v+"_"+k+"zoom"]}"><span class="{style2}">Crop · {close_labels}</span></div>'
        html+="</section></article>"
    (dest/"inspection.html").write_text(html+"</html>",encoding="utf8")


if __name__=="__main__":
    for archive in (MISSION,p.DEFAULT):
        evaluate(archive)




