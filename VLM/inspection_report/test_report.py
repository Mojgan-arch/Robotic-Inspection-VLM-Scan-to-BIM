import unittest
import inspection_report as r


class Decision(unittest.TestCase):
    def setUp(self):
        self.a = dict.fromkeys(r.FIELDS, "fixture")
        self.a["decision"] = "READY"
        self.e = dict(identity_verified=True, complete=True, all_supported=True, vetoes=[])

    def test_ready(self):
        self.assertEqual(r.adjudicate(self.a, self.e), "READY")

    def test_identity(self):
        self.e["identity_verified"] = False
        self.assertEqual(r.adjudicate(self.a, self.e), "REQUEST_EVIDENCE")

    def test_pending(self):
        self.e["complete"] = False
        self.assertEqual(r.adjudicate(self.a, self.e), "REVIEW")

    def test_veto(self):
        self.e["vetoes"] = ["base"]
        self.assertEqual(r.adjudicate(self.a, self.e), "RESOLVE_CONFLICT")

    def test_model_request(self):
        self.a["decision"] = "REQUEST_EVIDENCE"
        self.assertEqual(r.adjudicate(self.a, self.e), "REQUEST_EVIDENCE")

    def test_missing(self):
        del self.a["A"]
        self.assertRaises(ValueError, r.adjudicate, self.a, self.e)

    def test_incomplete(self):
        images, evidence = r.inputs()
        self.assertEqual(len(images), 3)
        self.assertRaises(RuntimeError, r.generate, images, evidence, lambda *args: {})
