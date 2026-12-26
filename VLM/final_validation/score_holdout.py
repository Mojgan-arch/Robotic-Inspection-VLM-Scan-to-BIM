"""Separate evaluator. Labels are never passed to mission.py."""
import argparse
from mission import LOCK, ROOT, PARTS, overlaps, read, p, fingerprint, sources
from pathlib import Path


def score(labels,records,dev):
    if not labels or len(records)!=len(labels):
        raise ValueError("Need one prediction per labeled archive")
    seen=list(dev)
    counts=dict(tp=0,tn=0,fp=0,fn=0)
    identity=components=failed=0
    for truth,pred in zip(labels,records):
        fp=pred["input"]
        if (pred["split"]!="candidate" or truth["archive"]!=fp["archive"]
            or any(overlaps(fp,x) for x in seen)):
            raise ValueError("Not a distinct holdout")
        seen.append(fp)
        if (truth.get("independent_capture") is not True or not truth.get("reviewer","").strip()
            or set(truth["visible"])!=set(PARTS)
            or any(type(v)!=bool for v in [truth["target"],*truth["visible"].values()])):
            raise ValueError("Invalid annotation")
        expected=truth["target"] and all(truth["visible"].values())
        valid=pred["state"]=="FINISHED"
        if valid:
            if pred["decision"] not in ("COMPLETE","REINSPECT","HUMAN_REVIEW"):
                raise ValueError("Bad verdict")
            identity+=int(pred["identity"]==truth["target"])
            components+=sum(pred["verified"][k]==truth["visible"][k] for k in PARTS)
        else:
            failed+=1
        passed=valid and pred["decision"]=="COMPLETE"
        counts["tp" if passed and expected else "fp" if passed else "fn" if expected else "tn"]+=1
    n=len(records)
    return dict(n=n,unfinished=failed,**counts,identity_correct_over_all=identity/n,
                part_correct_over_all=components/(6*n),positive_recall=counts["tp"]/(counts["tp"]+counts["fn"])
                if counts["tp"]+counts["fn"] else None,
                false_completion_rate=counts["fp"]/(counts["fp"]+counts["tn"])
                if counts["fp"]+counts["tn"] else None)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("labels",type=Path)
    args=cli.parse_args()
    protocol=read(LOCK)
    if sources()!=protocol["sources"]:
        raise ValueError("Source drift")
    labels=read(args.labels)
    records=[]
    for row in labels:
        digest=row["archive"]
        if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("Invalid digest")
        folder=ROOT/digest
        record=read(folder/"prediction.json")
        if (record["protocol"]!=p.sha(LOCK.read_bytes()) or record["model"]!=protocol["model"]
            or record["input"]!=fingerprint((folder/"input.zip").read_bytes())):
            raise ValueError("Invalid trial provenance")
        records.append(record)
    result=score(labels,records,protocol["development"])
    result.update(protocol=p.sha(LOCK.read_bytes()),archives=[r["archive"] for r in labels],
                  labels_digest=p.sha(args.labels.read_bytes()))
    p.save(ROOT/("evaluation_"+result["labels_digest"]+".json"),result)
    print(result)


if __name__=="__main__":
    main()
