import unittest
from score import decide


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.a=dict(sha="A",tag="P-01")
        self.b=dict(sha="B",tag="P-01")

    def test_match(self):
        self.assertEqual(decide(self.a,self.b,"P-01"),"TAG_MATCH")

    def test_other(self):
        self.assertEqual(decide(self.a,self.b,"P-03"),"OTHER_ASSET")

    def test_insufficient(self):
        for other in (None,self.a,dict(self.b,tag=None)):
            self.assertEqual(decide(self.a,other,"P-01"),"REINSPECT")

    def test_conflict(self):
        self.assertEqual(decide(self.a,dict(self.b,tag="P-03"),"P-01"),"HUMAN_REVIEW")
