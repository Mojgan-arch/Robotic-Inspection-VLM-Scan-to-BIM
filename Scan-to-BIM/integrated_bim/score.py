"""Read-only assessment after IFC delivery. No parameters flow back to fitting."""
import os, sys, hashlib, json
from pathlib import Path
src=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(src/"geometry_refinement"))
sys.path.insert(0,str(src/"bim_accuracy"))
import audit

def score(run):
    audit.ev.REF=src.parents[1]/audit.ev.REF
    os.chdir(run)
    audit.audit()
    folder=audit.ev.OUT
    report=json.loads((folder/"comparison.json").read_bytes())
    if report["after"]["sha256"]["P01_refined.ifc"]!=hashlib.sha256(Path("P01.ifc").read_bytes()).hexdigest():
        raise ValueError("Audit and IFC differ")

if __name__=="__main__":
    score(Path(sys.argv[1]))
