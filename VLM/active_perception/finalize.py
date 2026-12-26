"""Require a reviewed link to the original inspection before running the final policy."""
import hashlib
import json
import sys
from pathlib import Path
from plates import ROOT

sys.path.insert(0,str(ROOT/"src/scan_bim/mission_decision"))
import decide


def linked(folder, evidence):
    candidate = json.loads((folder/"candidate.json").read_bytes())
    if candidate["target"] != "P-01" or candidate["action"] != "TAG_MATCH":
        return False
    station, = candidate["stations"]
    views = {2*station,2*station+1}
    matches = [r for r in candidate["observations"] if r["view"] in views and r["tag"] == "P-01"]
    if {r["view"] for r in matches} != views or len({r["sha256"] for r in matches}) != 2:
        return False
    records = evidence/"reviews.json"
    if not records.exists():
        return False
    proofs = {hashlib.sha256((folder/f"view{i}.png").read_bytes()).hexdigest() for i in views}
    return any(r["kind"]=="readable_tag" and r["approved"] is True and r["asset"]=="Pump 01"
               and r["sha256"] in proofs for r in json.loads(records.read_bytes()))


def main(folder):
    _, context, _ = decide.fuse()
    if not linked(folder, decide.v.V/"verification/evidence") or context["ledger"]["vetoes"]:
        raise SystemExit("No accepted link to original episode. Review required.")
    decide.run()
    decide.render()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
