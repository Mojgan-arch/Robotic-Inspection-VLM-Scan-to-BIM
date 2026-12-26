"""Run from the repository root with the project Python environment."""
import argparse, base64, io, json, itertools
from html import escape
from collect_blind import p, SEEDS, OUT, MISSION, run, request, contrast
from policy_gate import vote, decide, canonical
from strokes import verify


def check_record(patch,record):
    if record["sha"]!=(p.sha(patch) if patch else None):
        raise ValueError("Wrong OCR source")
    if [t["seed"] for t in record["trials"]]!=list(SEEDS):
        raise ValueError("Missing or repeated seed")
    for t in record["trials"]:
        for name,img in (("original",patch),("contrast",contrast(patch) if patch else None)):
            if img is None:
                if t[name] is not None:
                    raise ValueError("Unsupported reading")
            elif t[name+"_key"]!=p.sha(json.dumps(request(img,t["seed"]),sort_keys=True).encode()):
                raise ValueError("Request mismatch")


def combined(pixel,trials):
    a=vote(pixel,[t["original"] for t in trials])
    b=vote(pixel,[t["contrast"] for t in trials])
    candidates=sorted(set(a["candidates"]+b["candidates"]))
    conflict=a["conflict"] or b["conflict"] or len(candidates)>1
    tag=a["tag"] if a["tag"]==b["tag"] and not conflict else None
    return dict(tag=tag,candidates=candidates,conflict=conflict,original=a,contrast=b)


def evaluate(path):
    data=path.read_bytes()
    digest=p.sha(data)
    frames=p.capture(io.BytesIO(data))
    dest=OUT/digest
    baseline=json.loads((p.OUT/digest/"report.json").read_bytes())
    readings=json.loads((dest/"readings.json").read_bytes())
    assessment=baseline["assessment"]
    if digest!=baseline["archive_sha256"] or readings["model"]!=baseline["model_digest"]:
        raise ValueError("Wrong mission or model revision")
    rows=[]
    for i,(r,rgb,cloud,patch,expected) in enumerate(frames):
        label=r["station"]
        original=assessment["frames"][i]
        obs=baseline["observations"][i]
        if (any(original[k]!=r[k] for k in ("station","stamp","sha","episode","camera","pedestal"))
                or obs["view"]!=label or expected!=obs["review"]["expected_x"]):
            raise ValueError("Mismatched geometry or image")
        record=readings["records"][label]
        check_record(patch,record)
        pixel=verify(patch)
        trials=record["trials"]
        verified=combined(pixel["text"],trials)
        prior=vote(pixel["text"],[t.get("raw") for t in original["trials"]])
        ob=obs["observation"]
        rows.append(dict(r,crop=record["sha"],pixel=pixel,vote=verified,prior=prior,
                         visibility=ob["visibility"],intent=ob["intent"],center=ob["center_x"],expected=expected))
        if patch:
            (dest/(label+".png")).write_bytes(patch)
    joint=assessment["vlm"]
    held=any(e["suggestion"]["task"]=="HOLD" for e in baseline["plan"]["events"])
    def gate(items):
        return decide(items,joint,assessment["support"],p.fusion.NAMES[1:],held=held)
    result=gate(rows)
    previous=gate([dict(r,vote=r["prior"]) for r in rows])
    variants={}
    for i,seed in enumerate(SEEDS):
        # A sensitivity probe only. Never count a single seed as an operational vote.
        subset=[]
        for r in rows:
            v=r["vote"]
            a,b=(v[k]["raw"][i] for k in ("original","contrast"))
            tag=canonical(a) if canonical(a)==canonical(b)==r["pixel"]["text"] else None
            subset.append(dict(r,vote=dict(v,tag=tag)))
        variants[str(seed)]=gate(subset)["decision"]
    if result["decision"]=="COMPLETE" and (previous["decision"]!="COMPLETE" or
            any(x!="COMPLETE" for x in variants.values())):
        result["decision"]="HUMAN_REVIEW" if previous["decision"]=="HUMAN_REVIEW" else "REINSPECT"
        result["reasons"].append("Repeatability check failed")
    if previous["decision"]=="HUMAN_REVIEW":
        result["decision"]="HUMAN_REVIEW"
        result["reasons"].append("Archived OCR conflict")
    repeats=[]
    if (dest/"repeat.json").exists():
        audit=json.loads((dest/"repeat.json").read_bytes())
        if (audit["archive"]!=digest or audit["model"]!=readings["model"] or
            audit["images"]!=[r["sha"] for r in rows] or [a["seed"] for a in audit["runs"]]!=list(SEEDS)):
            raise ValueError("Incomplete or mismatched repeat measurements")
        for i,a in enumerate(audit["runs"]):
            batch=[]
            for r,o in zip(rows,a["observations"],strict=True):
                v=r["vote"]
                tag=v["tag"] if all(canonical(v[k]["raw"][i])==v["tag"] for k in ("original","contrast")) else None
                batch.append(dict(r,visibility=o["visibility"],center=o["center_x"],intent=o["intent"],vote=dict(v,tag=tag)))
            check=decide(batch,a["joint"],assessment["support"],p.fusion.NAMES[1:],held=held)
            repeats.append(dict(check,seed=a["seed"],proposal=a["joint"]["action"]))
    result["identity_confirmed"]=bool(result["pairs"] and result["links"] and result["decision"]!="HUMAN_REVIEW")
    result["before_repeat"]=result["decision"]
    if not repeats or any(a["decision"]!="COMPLETE" for a in repeats):
        result["decision"]="HUMAN_REVIEW" if any(a["decision"]=="HUMAN_REVIEW" for a in repeats+[result]) else "REINSPECT"
        result["reasons"].append("Repeat coverage not verified")
    result["repeat_gaps"]=sorted({k for a in repeats for k in a["gaps"]})
    result["repeat_checks"]=repeats

    report=dict(archive_sha256=digest,episode=assessment["episode"],model_digest=readings["model"],
                baseline=baseline["result"]["decision"],proposal=joint["action"],rows=rows,
                archived_reconciled=previous,seed_probes=variants,result=result,formal_approval=False)
    p.save(dest/"decision.json",report)
    write_report(dest,report)
    print(dest/"inspection.html",report["baseline"],result["decision"],result["pairs"],result["links"],variants)
    return report


def write_report(dest,d):
    r=d["result"]
    page="""<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>بازرسی پمپ ۰۱</title>
<style>body{background:#f2f6f7;color:#173543;max-width:1060px;margin:4% auto;font:17px/2 Tahoma,sans-serif}
article,header{background:white;border-radius:14px;padding:20px;margin:12px}
header{background:#153845;color:white}section{display:flex}section article{flex:1;min-width:0}
img{width:100%;height:110px;object-fit:contain}code{direction:ltr;display:inline-block}b{color:#026d69}
@media(max-width:750px){section{display:block}}</style>"""
    page+=f'<header><code>{escape(d["episode"])}</code><h1>بازرسی تصویری پمپ ۰۱ | {r["decision"]}</h1>نتیجهٔ قبلی لپ‌تاپ <code>{d["baseline"]}</code> · پیشنهاد مدل مشترک <code>{d["proposal"]}</code></header>'
    def pairs(items):
        return escape(" / ".join(" + ".join(k[-1] for k in pair) for pair in items) or "—")
    page+=f'<article>تأیید پلاک از دو نما <code>{pairs(r["pairs"])}</code><br>ارتباط مکانی و تصویری <code>{pairs(r["links"])}</code><br>'+escape(" · ".join(r["reasons"]))+'</article><section dir="ltr">'
    page+='</section><article>تأیید هویت در داده‌های شبیه‌ساز '+('بله' if r["identity_confirmed"] else 'خیر')+'<br>تعداد بازآزمایی پوشش قطعات '+str(len(r["repeat_checks"]))+'<br>قطعات نامطمئن در بازآزمایی <code>'+escape(", ".join(r["repeat_gaps"]) or "—")+'</code></article><section dir="ltr">'
    for row in d["rows"]:
        label=row["station"]
        v=row["vote"]
        page+=f'<article><b>{label}</b>'
        if row["crop"]:
            page+='<img alt="plate" src="data:image/png;base64,'+base64.b64encode((dest/(label+".png")).read_bytes()).decode()+'">'
        for key in ("original","contrast"):
            page+='<br>'+key+'<br><code>'+escape(" · ".join(t or "?" for t in v[key]["raw"]))+'</code>'
        page+='<br>Stroke check &nbsp;'+escape(row["pixel"]["text"] or "—")+'<br>Accepted &nbsp;<b>'+escape(v["tag"] or "Unconfirmed")+'</b><br>Assembly &nbsp;'+escape(row["visibility"])+'</article>'
    page+='</section><article>آزمون حساسیت به مقدار اولیه با ثابت نگه داشتن تحلیل تصویر و هندسه<br><code>'+escape(str(d["seed_probes"]))+'</code><p>هر دو نسخهٔ یک تصویر متعلق به همان نما هستند. رأی پلاک از شواهد تصویری مجموعه جداست. متن آزاد مدل در صدور نتیجه نقشی ندارد. نتیجه فقط دربارهٔ پوشش تصویری در شبیه‌ساز است.</p><a href="decision.json">جزئیات محاسبات</a></article></html>'
    (dest/"inspection.html").write_text(page,encoding="utf8")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("archive",nargs="?",type=p.Path,default=MISSION)
    cli.add_argument("--fresh",action="store_true")
    args=cli.parse_args()
    if args.fresh:
        p.reader.serve(lambda:run(args.archive))
    evaluate(args.archive)

