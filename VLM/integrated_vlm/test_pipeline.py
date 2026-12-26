import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import pipeline as p
from publish import reconcile


class TestInspection(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(station=k,sha=k,camera=[i*.5,0,0],pedestal=[0,0,0],
                          votes=dict(conflict=False,states=["P-01"]*3,sha=k),
                          tag="P-01" if i else None) for i,k in enumerate("ABC")]
        self.plan = dict(candidate_views=["B","C"],events=[])
        parts = p.fusion.NAMES[1:]
        self.a = dict(frames=self.rows,vlm=dict.fromkeys(parts,"VISIBLE"),
                      support={k:dict(supported=True) for k in parts},visual_disposition="COMPLETE")
        self.a["vlm"]["action"]="COMPLETE"

    def decision(self):
        return reconcile(self.a,self.plan)["decision"]

    def test_baseline(self):
        self.assertEqual(self.decision(),"COMPLETE")

    def test_disagree(self):
        self.rows[0]["votes"]["states"][0]="P-02"
        self.assertEqual(self.decision(),"HUMAN_REVIEW")

    def test_repeat(self):
        self.rows[1]["votes"]["sha"]="C"
        self.assertEqual(self.decision(),"REINSPECT")

    def test_baseline_too_short(self):
        self.rows[1]["camera"]=[.9,0,0]
        self.assertEqual(self.decision(),"REINSPECT")

    def test_missing_part(self):
        del self.a["support"]["base"]
        self.assertEqual(self.decision(),"REINSPECT")

    def test_veto(self):
        self.a["vlm"]["action"]="REQUEST_EVIDENCE"
        self.assertEqual(self.decision(),"REINSPECT")

    def test_hold(self):
        self.plan["events"].append(dict(suggestion=dict(task="HOLD")))
        self.assertEqual(self.decision(),"REINSPECT")

    def test_cache(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(p,"OUT",Path(tmp)), patch.object(p.reader,"api") as api:
            body=dict(model=p.reader.MODEL)
            api.return_value=dict(done=True,done_reason="stop",message=dict(content="ok",thinking="private"))
            p.Model("one","auto")("chat",body)
            self.assertEqual(p.Model("one","replay")("chat",body)["message"],dict(content="ok"))
            with self.assertRaises(SystemExit):
                p.Model("two","replay")("chat",body)
            api.assert_called_once()

if __name__=="__main__":
    unittest.main()

