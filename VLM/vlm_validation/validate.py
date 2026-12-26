"""Offline-only validation. No ROS, model calls or evaluation poses."""
import hashlib, json, sys, zipfile
from pathlib import Path
from itertools import combinations

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/"outputs/vlm"
sys.path.insert(0,str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/go2_inspection"))
from onboard_io import consensus, fusion


def verdict(rows, parts, vlm):
    identity = consensus(rows)
    if identity=="HUMAN_REVIEW" or vlm.get("action")=="HUMAN_REVIEW":
        return "HUMAN_REVIEW"
    distinct = len({r["sha"] for r in rows})==len(rows)==3
    if not distinct or identity!="TAG_MATCH" or vlm.get("action")!="COMPLETE":
        return "REINSPECT"
    if any(vlm.get(k)!="VISIBLE" or not parts.get(k,{}).get("supported") for k in fusion.NAMES[1:]):
        return "REINSPECT"
    return "COMPLETE"


def run(path):
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    result=next(r for r in json.loads((OUT/"robust_validation/validation.json").read_bytes())
                if r["digest"]==digest and r["source"]=="Archived VLM")
    with zipfile.ZipFile(path) as z:
        a=json.loads(z.read("onboard_20261222_024105/decision.json"))
    rows,parts,vlm=a["frames"],result["parts"],a["vlm"]
    tests=[]
    def case(name,expected,frames=rows,geometry=parts,model=vlm):
        actual=verdict(frames,geometry,model)
        tests.append(dict(case=name,expected=expected,actual=actual,passed=actual==expected))
    case("Recorded data","COMPLETE")
    for pair in combinations(rows,2):
        case("Only "+" and ".join(r["station"] for r in pair),"REINSPECT",pair)
    case("Duplicate image","REINSPECT",[rows[1],rows[1],rows[2]])
    for i,r in enumerate(rows):
        if r["tag"]=="P-01":
            case("Hide "+r["station"],"REINSPECT",[dict(x,tag=None) if x is r else x for x in rows])
    for tag in ("P-02","P-03","P-04"):
        case("Inject "+tag,"HUMAN_REVIEW",[dict(rows[0],tag=tag),*rows[1:]])
    for name in fusion.NAMES[1:]:
        case("Missing geometry "+name,"REINSPECT",geometry={**parts,name:{"supported":False}})
        case("Unclear "+name,"REINSPECT",model={**vlm,name:"UNCLEAR"})
    case("Model veto","REINSPECT",model={**vlm,"action":"REINSPECT"})
    views={r["station"]:r["tag"] for r in rows}
    pairs=[[x["station"],y["station"]] for x,y in combinations(rows,2) if consensus([x,y])=="TAG_MATCH"]
    fixed,=list((OUT/"active_perception").glob("*/all_views.json"))
    reads=json.loads(fixed.read_bytes())
    separate=[[reads[f"view{i}"]["tag"],reads[f"view{i+1}"]["tag"]] for i in range(0,8,2)]
    report=dict(archive_sha256=digest,plate_reads=views,verified_pairs=pairs,
                recorded_coverage=tests[0]["actual"],formal_approval=False,
                components={k:dict(model=vlm[k],support=v["supported"]) for k,v in parts.items()},
                separate_fixed_camera_pairs=separate,checks=tests)
    out=OUT/"vlm_validation"
    out.mkdir(exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,indent=2))
    lines=["# Pump 01 archived inspection", "", "Visual coverage **"+report["recorded_coverage"]+"**",
           "","This verdict applies only to the archived simulation. Equipment condition and autonomous arrival remain unverified.",
           "","View | Plate reading","---|---",*[f"{k} | {v or 'Unconfirmed'}" for k,v in views.items()],
           "","Verified pairs "+json.dumps(pairs),"","The original all-view plate claim exceeds the recorded OCR evidence.",
           "","Component | Joint model | Geometry supported","---|---|---",
           *[f"{k} | {vlm[k]} | {v['supported']}" for k,v in parts.items()],
           "","Separate stationary camera pairs "+json.dumps(separate),
           "","These pairs do not enter the onboard decision.","","Offline checks | Expected | Observed","---|---|---",
           *[f"{t['case']} | {t['expected']} | {t['actual']}" for t in tests]]
    (out/"REPORT.md").write_text("\n".join(lines)+"\n")
    print(len(tests),sum(t["passed"] for t in tests),views,pairs,separate)
    if not all(t["passed"] for t in tests):
        raise SystemExit("Unexpected result")


if __name__=="__main__":
    run(Path.home()/"Downloads/Telegram Desktop/onboard_20261222_024105.zip")
