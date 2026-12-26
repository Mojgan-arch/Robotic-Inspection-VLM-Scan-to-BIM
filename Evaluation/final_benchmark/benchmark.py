"""Read-only, fixed-cohort evaluation. Run from the repository root."""
import ast, csv, hashlib, io, json, sys, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bim_accuracy"))
import evaluate
from render import publish

ROOT=Path("outputs/integrated_bim")
FRESH=ROOT/"fresh_v3819m66"
REPLAY=ROOT/"recorded_n9sooprv"
OUT=Path("outputs/final_benchmark")
CAPTURE="33933fab9f7ab6b075b066e6854fa55b7dc8dd4523789515da59dff2feb2841b"

def check(ok,reason):
    if not ok:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def verify(run,mode):
    status=read(run/"status.json")
    check((status["state"],status["mode"])==("FINISHED",mode),"Unfinished or incorrect mode")
    raw=(run/"onboard.zip").read_bytes()
    check(sha(raw)==status["archive_sha256"]==CAPTURE,"Capture mismatch")
    with zipfile.ZipFile(run/"delivery.zip") as z:
        check(z.testzip() is None and json.loads(z.read("status.json"))==status,"Delivery corrupt")
        check(sha(z.read("P01.ifc"))==status["ifc_sha256"]==sha((run/"P01.ifc").read_bytes()),"IFC mismatch")
        vision=json.loads(z.read("inspection.json"))
        check(vision==read(run/"inspection.json"),"Inspection mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(json.loads(z.read("resume.json"))["resumed"] is True,"Episode mismatch")
        images=[]
        for v,row in zip("ABC",vision["frames"],strict=True):
            key="scan_"+v
            with np.load(io.BytesIO(z.read(key+".npz")),allow_pickle=False) as a:
                check(str(a["station"])==key and sha(a["d455_image"].tobytes() if mode=="fresh" else z.read(key+"_plate.png"))==row["sha"],"View evidence mismatch")
            images.append(z.read(key+".png"))
    check(len(images)==3 and len(set(images))==3,"Repeated or missing image")
    check(vision["visual_disposition"]=="COMPLETE" and vision["tag_status"]=="TAG_MATCH","Review decision")
    check(len(vision["support"])==6 and all(v["supported"] and vision["vlm"][k]=="VISIBLE"
          for k,v in vision["support"].items()),"Incomplete component support")
    return vision,images

def geometry(run):
    result={}
    for phase,path in [("before",run/"outputs/scan_to_bim/pipe_reconstruction/P01_pipes.ifc"),("after",run/"P01.ifc")]:
        with patch.object(evaluate,"REC",path):
            rows,dims,stats=evaluate.compare()
        check(len(rows)==16 and len(dims)==37,"Scope changed")
        check(len(stats["matched"])==5 and not stats["missing"] and not stats["extra"],"Topology changed")
        result[phase]=stats
        result[phase+"_dims"]=dims
    return result

def csv_rows(name):
    with (Path("outputs/vlm")/name).open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))

def appendix():
    obs=csv_rows("reliability/observations.csv")
    cases=csv_rows("reliability/decisions.csv")
    paired=csv_rows("ablation/paired.csv")
    check((len(obs),len(cases),len(paired))==(17,40,16),"Archive scope changed")
    readable=[r for r in obs if r["expected"]]
    outcomes=[v==r["expected"] for r in readable for v in ast.literal_eval(r["states"])]
    arms={arm:sum(int(r["match"]) for r in paired if r["arm"]==arm) for arm in sorted({r["arm"] for r in paired})}
    return dict(correct=sum(outcomes),calls=len(outcomes),readable=len(readable),
                accepted=sum(bool(r["tag"]) for r in obs),inputs=len(obs),
                passed=sum(r["action"]==r["expected"] for r in cases),cases=len(cases),
                actions=dict(Counter(r["action"] for r in cases)),arms=arms)

def main():
    vision,images=verify(FRESH,"fresh")
    verify(REPLAY,"recorded")
    g=geometry(FRESH)
    replay=geometry(REPLAY)
    check(g["after_dims"]==replay["after_dims"] and g["after"]["all"]==replay["after"]["all"],"Replay differs")
    before,after=g["before"]["all"],g["after"]["all"]
    reduction={k:100*(1-after[k]/before[k]) for k in ("center_rmse_mm","dimension_mae_mm","dimension_max_mm")}
    changes=[]
    for a,b in zip(g["before_dims"],g["after_dims"],strict=True):
        check((a["part"],a["dimension"])==(b["part"],b["dimension"]),"Different measures")
        if abs(a["delta_mm"]-b["delta_mm"])>1e-7:
            changes.append([a["part"],abs(a["delta_mm"]),abs(b["delta_mm"])])
    plates=[sum(t["tag"]=="P-01" for t in r["trials"]) for r in vision["frames"]]
    counts=[r["tag"] for r in vision["frames"]]
    check(plates==[1,3,3] and counts==[None,"P-01","P-01"],"Review changed OCR outcomes")
    wall=read(FRESH/"outputs/scan_to_bim/global_registration/transform.json")
    metrics=dict(geometry=g,reduction_percent=reduction,changes=changes,ocr=plates,tags=counts,
                 capture=CAPTURE,model=vision["model"],archived=appendix(),east_p95_mm=wall["east_p95_abs_mm"],
                 runs={p.parent.name:read(p)["state"] for p in sorted(ROOT.glob("*/status.json"))
                       if read(p).get("archive_sha256")==CAPTURE})
    check(metrics["archived"]["arms"]==dict.fromkeys(("image","memory","reason","both"),2),"Review prompt comparison")
    check(len(changes)==3 and all(a>b for _,a,b in changes),"Review changed dimensions")
    check(metrics["runs"].get("recorded_ysh6uiu6")=="FAILED","Review build history")
    OUT.mkdir(exist_ok=True,parents=True)
    publish(OUT,metrics,images)
    print(OUT/"index.html",metrics["archived"],reduction)

if __name__=="__main__":
    main()


