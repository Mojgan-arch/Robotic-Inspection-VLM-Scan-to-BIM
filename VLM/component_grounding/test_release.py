import unittest
from verify_parts import PARTS,release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.parts={k:dict(verified=True) for k in PARTS}
        self.r=dict(identity_confirmed=True,before_repeat="COMPLETE",decision="REINSPECT",
                    reasons=["Repeat coverage not verified"],repeat_checks=[
                        dict(seed=s,proposal="COMPLETE",decision="REINSPECT",
                             reasons=["Incomplete visual or geometric coverage"]) for s in (13,61,107)])

    def test_fusion(self):
        from topology import qualify
        from itertools import product
        for g,t,w,c in product([True,False],repeat=4):
            self.assertEqual(qualify(g,t,w,c),g and t and (w or c))

    def test_allowed(self):
        self.assertEqual(release(self.r,self.parts),"COMPLETE")

    def test_each_component(self):
        for k in PARTS:
            self.assertEqual(release(self.r,dict(self.parts,**{k:dict(verified=False)})),"REINSPECT")

    def test_missing(self):
        self.parts.pop("base")
        self.assertEqual(release(self.r,self.parts),"REINSPECT")

    def test_identity(self):
        self.assertEqual(release(dict(self.r,identity_confirmed=False),self.parts),"REINSPECT")

    def test_review(self):
        self.r["repeat_checks"][1]["decision"]="HUMAN_REVIEW"
        self.assertEqual(release(self.r,self.parts),"HUMAN_REVIEW")

    def test_prior_hold(self):
        self.assertEqual(release(dict(self.r,before_repeat="REINSPECT"),self.parts),"REINSPECT")

    def test_association(self):
        self.r["repeat_checks"][0]["reasons"].append("No visual association linked to identity")
        self.assertEqual(release(self.r,self.parts),"REINSPECT")

    def test_missing_repeat(self):
        self.r["repeat_checks"].pop()
        self.assertEqual(release(self.r,self.parts),"REINSPECT")


if __name__=="__main__":
    unittest.main()

