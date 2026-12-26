"""Run after reconstruction. Reference access confined to this process."""
import sys, json, csv
from pathlib import Path
sys.path.insert(0,"src/scan_bim/bim_accuracy")
import evaluate as ev

def audit():
    old,prior,before=ev.compare()
    ev.REC=Path("outputs/scan_to_bim/geometry_refinement/P01_refined.ifc")
    ev.OUT=Path("outputs/evaluation/geometry_refinement")
    new,current,after=ev.compare()
    ev.save(new,current,after)
    if any(before[k]!=after[k] for k in ("matched","missing","extra","ports")):
        raise ValueError("Changed connectivity")
    changes=[]
    for a,b in zip(prior,current,strict=True):
        if (a["part"],a["dimension"])!=(b["part"],b["dimension"]):
            raise ValueError("Correspondence changed")
        if abs(a["delta_mm"]-b["delta_mm"])>1e-7:
            changes.append(dict(part=a["part"],dimension=a["dimension"],reference_mm=a["reference_mm"],
                         before_mm=a["reconstructed_mm"],after_mm=b["reconstructed_mm"],
                         old_error_mm=abs(a["delta_mm"]),new_error_mm=abs(b["delta_mm"])))
    if {r["part"] for r in changes}!={"P-01-Tail","drive_saddle","casing_foot"} or len(changes)!=3:
        raise ValueError("Unexpected change set")
    with (ev.OUT/"changes.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=changes[0].keys())
        writer.writeheader()
        writer.writerows(changes)
    path=ev.OUT/"index.html"
    panel="<h2>Refinement · absolute errors in mm</h2><table><tr><th>Quantity</th><th>Original</th><th>Refined</th></tr>"
    for r in changes:
        panel+=f'<tr><td>{r["part"]} / {r["dimension"]}</td><td>{r["old_error_mm"]:.3f}</td><td>{r["new_error_mm"]:.3f}</td></tr>'
    for key in ("center_rmse_mm","dimension_mae_mm","dimension_max_mm"):
        panel+=f'<tr><td>{key}</td><td>{before["all"][key]:.3f}</td><td>{after["all"][key]:.3f}</td></tr>'
    panel+="</table><p>Same-scene development comparison. The side tangent uses only view A. The original delivery remains unchanged.</p>"
    path.write_text(path.read_text(encoding="utf8").replace("</header>","</header>"+panel),encoding="utf8")
    (ev.OUT/"comparison.json").write_text(json.dumps(dict(before=before,after=after,changes=changes),indent=2))
    print(changes,after["all"])
if __name__=="__main__":
    audit()
