"""Policy sees response categories and camera provenance only."""
from collections import Counter
import math
import re


def outcome(r):
    if r.get("error"):
        return "ERROR"
    raw=r.get("raw","")
    if raw=="UNKNOWN":
        return raw
    return raw if re.fullmatch(r"P-[0-9]{2}",raw) and raw==r.get("tag") else "INVALID"


def summarize(results,source,sha,minimum=2):
    states=[outcome(r) for r in results]
    if len(states)!=3 or minimum not in (1,2,3):
        raise ValueError("Expected three responses and a threshold from one to three")
    counts=Counter(states)
    ids=[k for k in counts if k.startswith("P-")]
    entropy=-sum(n/3*math.log2(n/3) for n in counts.values())
    votes=max((counts[k] for k in ids),default=0)
    conflict=len(ids)>1
    tag=ids[0] if not conflict and votes>=minimum else None
    return dict(source=source,sha=sha,states=states,entropy_bits=abs(entropy),
                support=votes/3,conflict=conflict,tag=tag)


def decide(a,b,target):
    present=[x for x in (a,b) if x]
    if any(x["conflict"] for x in present):
        return "HUMAN_REVIEW"
    if len(present)<2 or a["source"]==b["source"] or a["sha"]==b["sha"]:
        return "REINSPECT"
    if not a["tag"] or not b["tag"]:
        return "REINSPECT"
    if a["tag"]!=b["tag"]:
        return "HUMAN_REVIEW"
    return "TAG_MATCH" if a["tag"]==target else "OTHER_ASSET"


def ratio(a,b):
    return a/b if b else None


def metrics(pairs,target):
    tp=sum(t==target and p==target for t,p in pairs)
    fp=sum(t!=target and p==target for t,p in pairs)
    fn=sum(t==target and p!=target for t,p in pairs)
    tn=len(pairs)-tp-fp-fn
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=ratio(tp,tp+fp),
                recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn))
