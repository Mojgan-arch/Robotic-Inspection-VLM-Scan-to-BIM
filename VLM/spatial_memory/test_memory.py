import json, unittest
import memory as mm
import replay


class MemoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=json.loads((mm.OUT/"memory.json").read_text())

    def test_cells(self):
        self.assertEqual(mm.cell(-.01,.5),(-1,1))
        rows=mm.visits([[i,x,0,0] for i,x in enumerate([0,.1,.7,.2])])
        self.assertEqual([r["entries"] for r in rows],[2,1])

    def test_no_future(self):
        for i,v in enumerate(self.m["views"]):
            c=mm.context(self.m,v["stamp_ns"],0,0,0,["RIGHT"])
            self.assertEqual(c["prior_views"],["preflight","A","B"][:i])
            self.assertEqual(list(c["novelty"]),["RIGHT"])
            self.assertEqual([g["views"] for g in c["landmarks"]],[list("AB"[:i-1])] if i>1 else [])

    def test_separate(self):
        views=[dict(id=str(x),surface_m=[x,0,0]) for x in (0,.8,1.6)]
        self.assertEqual(len(mm.clusters(views)),2)

    def test_recall(self):
        c=mm.recall(self.m,4,8,0,[])
        self.assertFalse(c["landmarks"][0]["identity_verified"])
        self.assertEqual(c["novelty"],{})
        self.assertLess(c["landmarks"][0]["distance_m"],.5)

    def test_prompt(self):
        def fake(endpoint,payload):
            message=payload["messages"][0]["content"]
            self.assertIn('"prior_views": ["preflight", "A"]',message)
            self.assertNotIn('"views": ["A", "B"]',message)
            return dict(done_reason="stop",message=dict(content=json.dumps(
                dict(visible=False,action="STOP",cue="test"))))
        self.assertEqual(replay.decide(self.m,"B",fake)["proposal"]["action"],"STOP")

    def test_image_binding(self):
        altered=json.loads(json.dumps(self.m))
        altered["views"][1]["sha256"]="changed"
        with self.assertRaises(ValueError):
            replay.decide(altered,"A",None)
