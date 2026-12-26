import unittest
import numpy as np
from acquire import search
from reader import read


class Acquisition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames = {}
        for i in range(8):
            a = np.full((720,1280,3),i,np.uint8)
            a[510:610,480:800] = [230,200,12]
            cls.frames[f"view{i}"] = a

    def replay(self, tags, frames=None):
        queue = iter(tags)
        return search(frames or self.frames, lambda _: dict(tag=next(queue)))

    def test_select(self):
        r = self.replay(["P-02","P-01","P-01","P-04","P-03"])
        self.assertEqual((r["stations"],r["action"],len(r["observations"])),([1],"TAG_MATCH",5))
        self.assertFalse(r["reviewer_approved"])

    def test_duplicate(self):
        frames = dict(self.frames,view1=self.frames["view0"])
        self.assertEqual(self.replay(["P-01","P-02","P-03","P-04"],frames)["action"],"REINSPECT")

    def test_disagree(self):
        self.assertEqual(self.replay(["P-01","P-02","P-02","P-03","P-04"])["action"],"HUMAN_REVIEW")

    def test_ambiguous(self):
        self.assertEqual(self.replay(["P-01"]*8)["action"],"HUMAN_REVIEW")

    def test_unknown(self):
        self.assertEqual(self.replay([None]*8)["action"],"REINSPECT")

    def test_partial(self):
        self.assertRaises(RuntimeError,read,b"x",lambda *a: {})

    def test_no_hint(self):
        def fake(endpoint,payload):
            self.assertNotIn("P-01",str(payload))
            return dict(done=True,done_reason="stop",message=dict(content='{"text":"P-O1"}'),total_duration=1)
        self.assertIsNone(read(b"test",fake)["tag"])

class Approval(unittest.TestCase):
    def test_external_review(self):
        import tempfile, json, hashlib
        from pathlib import Path
        from finalize import linked
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)
            c = dict(target="P-01",action="TAG_MATCH",stations=[1],observations=[])
            for i in (2,3):
                (p/f"view{i}.png").write_bytes(bytes([i]))
                c["observations"].append(dict(view=i,tag="P-01",sha256=str(i)))
            (p/"candidate.json").write_text(json.dumps(c))
            self.assertFalse(linked(p,p))
            r = dict(kind="readable_tag",approved=True,asset="Pump 01",
                     sha256=hashlib.sha256(bytes([2])).hexdigest())
            (p/"reviews.json").write_text(json.dumps([r]))
            self.assertTrue(linked(p,p))
            (p/"view2.png").write_bytes(b"changed")
            self.assertFalse(linked(p,p))
