"""Offline evaluation only. Never imported by inference."""
from itertools import permutations
import json
from resolve import evaluate,check_record,combined
from collect_blind import p,OUT,MISSION
from policy_gate import decide,vote
from strokes import verify


def audit():
    rep=evaluate(MISSION)
    rows=rep["rows"]
    ref=json.loads((p.OUT/rep["archive_sha256"]/"report.json").read_bytes())["assessment"]
    joint=ref["vlm"]
    def gate(items=rows,j=joint,held=False):
        return decide(items,j,ref["support"],p.fusion.NAMES[1:],held=held)
    tests={}
    def test(name,ok):
        if not ok:
            raise AssertionError(name)
        tests[name]=True
    a,b,c=rows
    test("positive",gate()["decision"]=="COMPLETE")
    test("permutations",all(gate(x)==gate() for x in permutations(rows)))
    test("prose",gate(j=dict(joint,reason="A B"))==gate())
    for key,value in dict(crop=None,sha=c["sha"],episode="mixed",stamp=c["stamp"],
                          pedestal=[100]*len(a["pedestal"]),camera=c["camera"],
                          vote=vote(None,[])).items():
        test(key,gate([dict(a,**{key:value}),b,c])["decision"]!="COMPLETE")
    test("wrong",gate([a,dict(b,vote=vote("P-02",["P-02"]*3)),c])["decision"]=="HUMAN_REVIEW")
    test("letter",vote("P-01",["F-01"]*3)["tag"] is None)
    test("context",gate([a,dict(b,visibility="absent"),c])["decision"]=="REINSPECT")
    test("gap",gate(j=dict(joint,base="UNCLEAR"))["decision"]=="REINSPECT")
    test("veto",gate(j=dict(joint,action="REINSPECT"))["decision"]=="REINSPECT")
    test("hold",gate(held=True)["decision"]=="REINSPECT")
    test("repeat veto",all(x["decision"]=="COMPLETE" for x in rep["result"]["repeat_checks"]) or rep["result"]["decision"]!="COMPLETE")
    saved=json.loads((OUT/"controls/readings.json").read_bytes())
    test("model",saved["model"]==rep["model_digest"])
    scores=[]
    for i in range(8):
        key=f"original_{i}"
        patch=(p.ROOT/"outputs/vlm/multi_scenario"/(key+".png")).read_bytes()
        record=saved["records"][key]
        check_record(patch,record)
        pred=combined(verify(patch)["text"],record["trials"])["tag"]
        scores.append(dict(view=key,prediction=pred,expected=f"P-0{i//2+1}"))
    p.save(OUT/"validation.json",dict(tests=tests,controls=scores))
    print(len(tests),[s["prediction"] for s in scores])


if __name__=="__main__":
    audit()
