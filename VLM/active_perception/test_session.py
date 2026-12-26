import unittest
from session_review import pairs


class Consensus(unittest.TestCase):
    def test_match(self):
        self.assertEqual(pairs(["P-03","P-01","P-02","P-04"] * 2),"HUMAN_REVIEW")
        self.assertEqual(pairs([v for i in [3,1,2,4] for v in [f"P-0{i}"]*2]),"TAG_MATCH")

    def test_repeat(self):
        self.assertEqual(pairs(["P-01"]*8),"HUMAN_REVIEW")

    def test_missing(self):
        self.assertEqual(pairs([None]*8),"REINSPECT")
        self.assertRaises(ValueError,pairs,[])
