import json
import tempfile
import unittest
from pathlib import Path
import verify as v


class Verification(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        (self.folder / "proof").write_bytes(b"fixture")
        self.parts = {n: dict(supported=True) for n in v.fusion.NAMES[1:]}
        identity = dict(kind="registered_inventory", asset="Pump 01", reviewer="fixture",
                        episode=v.RUN, binding="sample", association="synthetic test",
                        file="proof", sha256=v.digest(b"fixture"), approved=True)
        self.rows = [identity] + [dict(identity, kind="component_review", part=n) for n in self.parts]

    def check_rows(self):
        (self.folder / "reviews.json").write_text(json.dumps(self.rows))
        return v.decide(self.parts, self.folder, "sample")

    def test_complete(self):
        self.assertTrue(self.check_rows()["complete"])

    def test_missing_identity(self):
        self.rows.pop(0)
        self.assertFalse(self.check_rows()["complete"])

    def test_conflict(self):
        self.rows.append(dict(self.rows[0], asset="Pump 02"))
        self.assertFalse(self.check_rows()["identity_verified"])

    def test_rejection(self):
        self.rows.append(dict(self.rows[1], approved=False))
        self.assertFalse(self.check_rows()["complete"])

    def test_wrong_episode(self):
        self.rows[0]["episode"] = "other"
        self.assertRaises(ValueError, self.check_rows)

    def test_changed_proof(self):
        (self.folder / "proof").write_bytes(b"changed")
        self.assertRaises(ValueError, self.check_rows)

    def test_missing_support(self):
        self.parts["base"]["supported"] = False
        self.assertFalse(self.check_rows()["complete"])

    def test_pixels(self):
        xy = v.np.array([[0, 0], [1, 1]] * 15)
        self.assertEqual(v.support(xy, [0, 0, 1, 1]), .5)
        self.assertIsNone(v.support(xy[:29], [0, 0, 1, 1]))
