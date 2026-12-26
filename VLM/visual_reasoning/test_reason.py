import unittest, json
import numpy as np
from reason import observe
from review import project, audit


class TestReasoning(unittest.TestCase):
    def test_projection(self):
        pose=np.array([0,0,0,0,0,0,1.])
        k=[320,0,320,0,320,240]
        self.assertEqual(project([17.85,18.2,0],pose,k),500)
        self.assertEqual(project([17.85,17.2,0],pose,k),250)
        self.assertIsNone(project([20,18.2,0],pose,k))
        self.assertIsNone(project([17.85,18.2,4],pose,k))

    def test_conflict(self):
        d=dict(visibility="visible",intent="INSPECT",center_x=500)
        self.assertEqual(audit(d,250,True)["intent"],"INSPECT")
        self.assertEqual(audit(d,249,True)["intent"],"CLARIFY")
        self.assertEqual(audit(d,None,True)["intent"],"CLARIFY")
        self.assertFalse(audit(d,None,False)["identity_verified"])

    def test_occlusion(self):
        d=dict(visibility="absent",intent="SEARCH",center_x=0)
        self.assertEqual(audit(d,500,True)["intent"],"CLARIFY")
        self.assertEqual(audit(d,None,False)["intent"],"SEARCH")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            observe(b"img",{},lambda *args:dict(done=True,done_reason="stop",
                message=dict(content="{}")))

    def test_truncated(self):
        calls=[]
        def infer(endpoint,payload):
            calls.append(payload)
            return dict(done_reason="length")
        with self.assertRaises(RuntimeError):
            observe(b"img",{},infer)
        self.assertEqual(len(calls),2)

    def test_causal(self):
        from reason import SOURCE,context
        m=json.loads((SOURCE/"memory.json").read_text())
        for i,v in enumerate(m["views"]):
            c=context(m,v["stamp_ns"],0,0,0,[])
            self.assertEqual(c["prior_views"],[x["id"] for x in m["views"][:i]])
            for g in c["landmarks"]:
                self.assertTrue(set(g["views"])<=set(c["prior_views"]))
