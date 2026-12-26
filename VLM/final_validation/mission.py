"""Single-archive offline VLM integration. No evaluation labels are loaded."""
import argparse, io, json, shutil, sys, zipfile
from pathlib import Path
from html import escape

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"component_grounding"))
import probe, relations, closeup, verify_parts as verify
import collect_blind as blind, repeat, resolve
from probe import p, PARTS, MISSION
ROOT=p.ROOT/"outputs/vlm/final_validation"
LOCK=HERE/"protocol.json"


def read(path):
    return json.loads(path.read_bytes())


def sources():
    dirs=[p.SRC/k for k in ("integrated_vlm","component_grounding","robust_identity","active_perception",
           "task_planning","visual_reasoning","inspection","reliability","pump_review","final_validation")]
    dirs.append(p.ROOT/"ros2_ws/src/scan_bim_bringup/mission01/go2_inspection")
    return {f.relative_to(p.ROOT).as_posix():p.sha(f.read_bytes()) for d in dirs for f in sorted(d.glob("*.py"))}


def fingerprint(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        rgb,depth,episodes=[],[],set()
        for label in p.STATIONS:
            hits=[n for n in z.namelist() if n.split("/")[-1]==label+".npz"]
            if len(hits)!=1:
                raise ValueError("Missing or repeated "+label)
            with p.np.load(io.BytesIO(z.read(hits[0])),allow_pickle=False) as a:
                rgb.append(p.sha(a["d455_image"].tobytes()))
                depth.append(p.sha(a["d455_points"].tobytes()))
                episodes.add(str(a["episode"]))
        if len(episodes)!=1 or len(set(rgb))!=3 or len(set(depth))!=3:
            raise ValueError("Mixed or repeated captures")
        return dict(archive=p.sha(data),episode=episodes.pop(),rgb=rgb,depth=depth)


def overlaps(a,b):
    return (a["archive"]==b["archive"] or a["episode"]==b["episode"] or
            any(set(a[k])&set(b[k]) for k in ("rgb","depth")))


def measure(data,dest,model):
    for view,k,_,image,question in relations.regions(data):
        key=view+"_"+k
        tile=closeup.zoom(image)
        for file,prompt,img,ask in (("relations.json",relations.QUESTION,image,
                                     lambda s:relations.predict(image,question,s)),
                                    ("close.json",probe.PROMPT,tile,lambda s:probe.infer(tile,s))):
            path=dest/file
            log=read(path) if path.exists() else dict(model=model,archive=dest.name,prompt=prompt,records={})
            log["records"][key]=dict(sha=p.sha(img),question=question if img is image else None,
                                     trials=[ask(s) for s in (13,61)])
            p.save(path,log)


def process(data,run,model,live):
    digest=p.sha(data)
    frames=p.capture(io.BytesIO(data))
    path=run/"input.zip"
    path.write_bytes(data)
    base,ids,parts=[run/key/digest for key in ("baseline","identity","components")]
    for folder in (base,ids,parts):
        folder.mkdir(parents=True,exist_ok=True)
    if live:
        actual=next(m["digest"] for m in p.reader.api("tags")["models"] if m["name"]==p.reader.MODEL)
        if actual!=model:
            raise ValueError("Model changed")
    else:
        for folder,old,files in ((ids,blind.OUT,["readings.json","repeat.json"]),
                                 (parts,probe.ROOT,["relations.json","close.json"])):
            for name in files:
                shutil.copyfile(old/digest/name,folder/name)
    # Scope the previous modules' output directories to this command.
    from contextlib import ExitStack
    from unittest.mock import patch
    with ExitStack() as stack:
        if live:
            stack.enter_context(patch.object(p,"OUT",base.parent))
        engine=p.Model(model,"fresh" if live else "replay")
        if not live:
            stack.enter_context(patch.object(p,"OUT",base.parent))
        for module in (resolve,repeat,blind,verify):
            stack.enter_context(patch.object(module,"OUT",ids.parent))
        stack.enter_context(patch.object(verify,"ROOT",parts.parent))
        p.process(frames,engine,base)
        if live:
            blind.run(path)
            repeat.repeat(path)
        identity=resolve.evaluate(path)
        if live:
            measure(data,parts,model)
        verify.evaluate(path)
    return read(base/"report.json"),identity,read(parts/"verification.json")


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("archive",nargs="?",type=Path,default=MISSION)
    cli.add_argument("--new",action="store_true",help="Require unseen captures and run fresh local inference")
    args=cli.parse_args()
    protocol=read(LOCK)
    if protocol["sources"]!=sources():
        raise ValueError("Frozen sources changed. Review the protocol before collecting trials.")
    data=args.archive.read_bytes()
    fp=fingerprint(data)
    dev=protocol["development"]
    known=any(fp["archive"]==f["archive"] for f in dev)
    if args.new and any(overlaps(fp,f) for f in dev):
        raise ValueError("Development data cannot be a holdout")
    if not args.new and not known:
        raise ValueError("Use --new for an unseen capture")
    run=ROOT/fp["archive"]
    if args.new and any(overlaps(fp,read(f)["input"]) for f in ROOT.glob("*/prediction.json")):
        raise ValueError("Repeated trial or shared RGB-D. Preserve the first result.")
    if args.new and run.exists():
        raise ValueError("Trial already registered. Preserve the first result.")
    run.mkdir(parents=True,exist_ok=not args.new)
    status=dict(input=fp,protocol=p.sha(LOCK.read_bytes()),model=protocol["model"],
                split="candidate" if args.new else "development",state="INCOMPLETE")
    p.save(run/"prediction.json",status)
    def task():
        return process(data,run,protocol["model"],args.new)
    base,identity,parts=p.reader.serve(task) if args.new else task()
    status.update(state="FINISHED",baseline=base["result"]["decision"],identity=parts["identity"],
                  identity_gate=parts["prior"],decision=parts["decision"],formal_approval=False,
                  verified={k:v["verified"] for k,v in parts["parts"].items()},
                  agreement=parts["cross_protocol_agreement"])
    publish(run,status)
    p.save(run/"prediction.json",status)
    print(status["split"],status["decision"],run/"index.html")


def publish(run,s):
    digest=s["input"]["archive"]
    tag="بازپخش دادهٔ توسعه" if s["split"]=="development" else "اجرای تازه، در انتظار ارزیابی مستقل"
    page=f"""<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>گزارش یکپارچه</title>
<style>body{{margin:6% auto;max-width:820px;background:#edf4f6;color:#17364a;font:18px/2 Tahoma}}
main{{background:white;border-radius:20px;padding:32px}}a{{color:#105b75}}code{{direction:ltr;display:inline-block}}</style>
<main>{tag}<h1>بازرسی تصویری Pump 01 · {s['decision']}</h1>
<code>{escape(s['input']['episode'])}</code>
<p>نتیجه اولیه {s['baseline']} · بررسی هویت و تکرارپذیری {s['identity_gate']} · پوشش قطعات {sum(s['verified'].values())} از ۶</p>
<p>تأیید هویت {'بله' if s['identity'] else 'خیر'} · تأیید همهٔ قطعات در هر دو روش {'بله' if s['agreement'] else 'خیر'}</p>
<p>تأیید هر قطعه به دو نمای معتبر در یک روش و شواهد هندسی نیاز دارد. نتیجه فقط پوشش تصویری در شبیه‌ساز را نشان می‌دهد.</p>"""
    for folder,name,label in [("baseline","report.html","تحلیل اولیه"),("identity","inspection.html","شواهد پلاک"),("components","inspection.html","جزئیات شش قطعه")]:
        page+=f'<p><a href="{folder}/{digest}/{name}">{label}</a></p>'
    (run/"index.html").write_text(page+"</main></html>",encoding="utf8")


if __name__=="__main__":
    main()

