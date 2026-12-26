"""Synthetic policy stress tests. No model predictions are modified on disk."""
from policy import decide, summarize


def stress():
    p=dict(raw="P-01",tag="P-01")
    q=dict(raw="P-02",tag="P-02")
    e=dict(error="timeout")
    samples={
        "one failed response":[p,p,e],
        "two failed responses":[p,e,e],
        "minority conflict":[p,p,q],
        "stable wrong second view":[q,q,q],
        "no response":[e,e,e],
    }
    out=[]
    for threshold in (1,2,3):
        def vote(v,i):
            return summarize(v,str(i),str(i),threshold)
        first=vote([p]*3,0)
        for label,seq in samples.items():
            action=decide(first,vote(seq,1),"P-01")
            out.append(dict(threshold=threshold,case=label,action=action))
        # P-01 is requested but both views of P-02 are consistently misread.
        out.append(dict(threshold=threshold,case="same incorrect P-01 in both views of P-02",
                        action=decide(first,vote([p]*3,1),"P-01")))
    return out
