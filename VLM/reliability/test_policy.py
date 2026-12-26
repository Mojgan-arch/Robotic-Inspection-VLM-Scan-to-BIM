import unittest
from policy import decide, summarize, metrics, outcome


def sample(tag):
    return dict(raw=tag,tag=tag)


class Reliability(unittest.TestCase):
    def setUp(self):
        self.p=sample("P-01")
        self.err={"error":"incomplete"}
        self.a=summarize([self.p]*3,"cam0","h0")
        self.b=summarize([self.p]*3,"cam1","h1")

    def test_entropy_is_not_confidence(self):
        for r in (self.err,dict(raw="P-"),dict(raw="UNKNOWN")):
            v=summarize([r]*3,"c","h")
            self.assertEqual((v["entropy_bits"],v["support"],v["tag"]),(0,0,None))

    def test_conflict_veto(self):
        for threshold in (1,2,3):
            mixed=summarize([self.p,self.p,sample("P-02")],"cam2","h2",threshold)
            self.assertIsNone(mixed["tag"])
            self.assertEqual(decide(self.a,mixed,"P-01"),"HUMAN_REVIEW")
            self.assertAlmostEqual(mixed["entropy_bits"],.918295834)

    def test_threshold(self):
        r=[self.p,self.err,self.p]
        self.assertEqual(summarize(r,"c","h")["tag"],"P-01")
        self.assertIsNone(summarize(r,"c","h",3)["tag"])

    def test_independence(self):
        for x in (None,self.a,dict(self.b,source="cam0"),dict(self.b,sha="h0")):
            self.assertEqual(decide(self.a,x,"P-01"),"REINSPECT")
        self.assertEqual(decide(self.a,self.b,"P-01"),"TAG_MATCH")
        self.assertEqual(decide(self.a,self.b,"P-02"),"OTHER_ASSET")

    def test_cross_view_disagreement(self):
        self.assertEqual(decide(self.a,dict(self.b,tag="P-02"),"P-01"),"HUMAN_REVIEW")

    def test_metrics(self):
        m=metrics([("a","a"),("b","a"),("a",None),(None,None)],"a")
        self.assertEqual([m[k] for k in ("tp","fp","fn","tn","f1")],[1,1,1,1,.5])
        self.assertIsNone(metrics([],"a")["precision"])

    def test_error_precedence(self):
        self.assertEqual(outcome(dict(self.p,error="truncated")),"ERROR")
        self.assertEqual(outcome(dict(raw="P-01",tag="P-02")),"INVALID")

    def test_synthetic_limits(self):
        from stress import stress
        rows=stress()
        self.assertEqual(len(rows),18)
        self.assertEqual([x["action"] for x in rows if x["case"]=="one failed response"],
                         ["TAG_MATCH","TAG_MATCH","REINSPECT"])
        self.assertEqual([x["action"] for x in rows if x["case"]=="minority conflict"],["HUMAN_REVIEW"]*3)
        self.assertTrue(all(x["action"]=="TAG_MATCH" for x in rows if x["case"].startswith("same incorrect")))
