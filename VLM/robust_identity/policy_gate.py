"""Read-only evidence reconciliation. No mission labels enter OCR."""
import itertools
import math
import re


def canonical(text):
    if isinstance(text,str) and re.fullmatch(r"[pP]-[0-9]{2}",text):
        return text.upper()


def vote(pixel, readings):
    ids={canonical(r) for r in readings} - {None}
    glyph=canonical(pixel)
    conflict=len(ids | ({glyph} if glyph else set()))>1
    count=sum(canonical(r)==glyph for r in readings) if glyph else 0
    return dict(tag=glyph if count>=2 and not conflict else None, matches=count,
                conflict=conflict, candidates=sorted(ids), raw=readings)


def decide(rows, joint, support, parts, target="P-01", held=False):
    """Require a connected identity and observation graph for a single assembly."""
    review,hold=[],[]
    if len(rows)!=3 or len({r["sha"] for r in rows})!=3 or len({r["station"] for r in rows})!=3:
        hold.append("Need three distinct frames")
    if len({r["episode"] for r in rows})!=1 or len({r["stamp"] for r in rows})!=3:
        hold.append("Mixed episode or duplicate timestamp")
    if held:
        hold.append("Planner HOLD")
    if joint.get("action")=="HUMAN_REVIEW":
        review.append("Joint model requested review")
    elif joint.get("action")!="COMPLETE":
        hold.append("Joint visual veto")
    gaps=[k for k in parts if joint.get(k)!="VISIBLE" or support.get(k,{}).get("supported") is not True]
    if gaps or len(parts)!=6:
        hold.append("Incomplete visual or geometric coverage")
    for r in rows:
        if r["vote"]["conflict"] or any(t!=target for t in r["vote"]["candidates"]):
            review.append("Conflicting identifier at "+r["station"])
    pairs,links,edges=[],[],[]
    for x,y in itertools.combinations(sorted(rows,key=lambda r:r["station"]),2):
        names=[x["station"],y["station"]]
        baseline=math.dist(x["camera"],y["camera"])
        gap=math.dist(x["pedestal"],y["pedestal"])
        if not math.isfinite(gap+baseline) or gap>.30:
            review.append("Inconsistent pedestal or pose")
            continue
        edges.append(dict(pair=names,baseline_m=baseline,pedestal_gap_m=gap))
        if baseline<.35 or x["sha"]==y["sha"]:
            continue
        if x["crop"] and y["crop"] and x["crop"]!=y["crop"] and x["vote"]["tag"]==y["vote"]["tag"]==target:
            pairs.append(names)
        if all(r["visibility"]=="visible" and 0<=r["center"]<=1000 and r["expected"] is not None
               and abs(r["center"]-r["expected"])<=250 for r in (x,y)):
            links.append(names)
    if not pairs:
        hold.append("Acquire two corroborated plate views")
    if not any(set(pair).intersection(link) for pair in pairs for link in links):
        hold.append("No visual association linked to identity")
    decision="HUMAN_REVIEW" if review else "REINSPECT" if hold else "COMPLETE"
    return dict(decision=decision,reasons=review+hold,pairs=pairs,links=links,edges=edges,gaps=gaps)
