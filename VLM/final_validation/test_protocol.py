import unittest
from mission import PARTS, overlaps, read, LOCK, sources
from score_holdout import score


def sample(key,target,decision):
    x=dict(archive=key,episode=key,rgb=[key],depth=[key])
    labels=dict(archive=key,reviewer="fixture",independent_capture=True,target=target,
                visible=dict.fromkeys(PARTS,True))
    return labels,dict(input=x,state="FINISHED",split="candidate",decision=decision,
                       identity=True,verified=dict.fromkeys(PARTS,True))


class Tests(unittest.TestCase):
    def test_lock(self):
        self.assertEqual(read(LOCK)["sources"],sources())

    def test_renamed(self):
        f=read(LOCK)["development"][0]
        self.assertTrue(overlaps(f,dict(f,archive="other",episode="new")))

    def test_depth(self):
        f=read(LOCK)["development"][0]
        self.assertTrue(overlaps(f,dict(f,archive="other",episode="new",rgb=["new"])))

    def test_leak(self):
        a,b=sample("a",True,"COMPLETE")
        with self.assertRaises(ValueError):
            score([a],[b],[b["input"]])

    def test_duplicate(self):
        a,b=sample("a",True,"COMPLETE")
        with self.assertRaises(ValueError):
            score([a,a],[b,b],[])

    def test_missing_part(self):
        a,b=sample("a",True,"COMPLETE")
        a["visible"]["base"]=False
        self.assertEqual(score([a],[b],[])["fp"],1)

    def test_wrong_pump(self):
        a,b=sample("a",False,"COMPLETE")
        self.assertEqual(score([a],[b],[])["false_completion_rate"],1)

    def test_unfinished(self):
        a,b=sample("a",True,"COMPLETE")
        b["state"]="INCOMPLETE"
        self.assertEqual(score([a],[b],[])["fn"],1)

    def test_positive(self):
        a,b=sample("a",True,"COMPLETE")
        r=score([a],[b],[])
        self.assertEqual(r["tp"],1)
        self.assertIsNone(r["false_completion_rate"])

    def test_annotation(self):
        a,b=sample("a",True,"COMPLETE")
        a["target"]="false"
        with self.assertRaises(ValueError):
            score([a],[b],[])


if __name__=="__main__":
    unittest.main()
