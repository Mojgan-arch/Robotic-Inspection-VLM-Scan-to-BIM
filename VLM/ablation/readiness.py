"""Independent, post-run evidence ledger. Never imported by inference."""
from pathlib import Path
import hashlib,json
from experiment import V,OUT
from score import read
PARTS={"base","pump_casing","drive_housing","shaft_or_coupling","side_connector","upper_connector"}


def assess(parts,records,folder,episode):
    known={p["name"] for p in parts}
    if known!=PARTS or len(parts)!=len(PARTS):
        raise ValueError("Expected six unique components")
    verified=set()
    identity=False
    for r in records:
        if r["episode"]!=episode or r["asset"]!="Pump 01" or not r["reviewer"].strip():
            raise ValueError("Unbound evidence")
        file=(folder/r["file"]).resolve()
        if not file.is_relative_to(folder.resolve()) or not file.is_file() or file.stat().st_size==0:
            raise ValueError("Missing or external evidence")
        if hashlib.sha256(file.read_bytes()).hexdigest()!=r["sha256"]:
            raise ValueError("Evidence digest mismatch")
        if r["approved"] is not True:
            continue
        if r["kind"] in ("readable_tag","registered_inventory"):
            identity=True
        elif r["kind"]=="component_review" and r["part"] in known:
            verified.add(r["part"])
        else:
            raise ValueError("Unknown evidence type")
    missing=sorted(p["name"] for p in parts if not p["supported"])
    pending=sorted(known-verified)
    return dict(missing_support=missing,pending_verification=pending,identity_verified=identity,
                complete=identity and not missing and not pending)


def run():
    archive=read(V/"spatial_memory/memory.json")
    ledger=OUT/"evidence.json"
    records=read(ledger) if ledger.exists() else []
    report=assess(read(V/"inspection/inspection.json")["parts"],records,OUT,archive["run"])
    (OUT/"readiness.json").write_text(json.dumps(report,indent=2))
    return report


if __name__=="__main__":
    print(run())
