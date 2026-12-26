import json
import unittest
import decide as d


class TestDecision(unittest.TestCase):
    def setUp(self):
        self.g = dict(vetoes=[], pending=[], identity_verified=True, all_supported=True)
        self.c = dict(ledger=self.g)

    def test_choice(self):
        for action in d.ACTIONS:
            self.assertEqual(d.resolve(action,self.c),action)

    def test_conflict(self):
        self.g["vetoes"] = ["identity"]
        for action in d.ACTIONS:
            self.assertEqual(d.resolve(action,self.c),"HUMAN_REVIEW")

    def test_missing_part(self):
        self.g["all_supported"] = False
        self.assertEqual(d.resolve("COMPLETE",self.c),"REINSPECT")

    def test_identity(self):
        self.g["identity_verified"] = False
        self.assertEqual(d.resolve("COMPLETE",self.c),"REQUEST_EVIDENCE")

    def test_review(self):
        self.g["pending"] = ["base"]
        self.assertEqual(d.resolve("COMPLETE",self.c),"HUMAN_REVIEW")

    def test_unknown(self):
        self.assertRaises(ValueError,d.resolve,"DRIVE",self.c)

    def test_incomplete(self):
        self.assertRaises(RuntimeError,d.generate,[],self.c,lambda *args:{})

    def test_inputs(self):
        images, context, _ = d.fuse()
        self.assertEqual(len(images),3)
        self.assertEqual(len(context["parts"]),6)
        self.assertNotIn("P-01",json.dumps(context))
        self.assertNotIn("decision",context)
