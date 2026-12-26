import unittest,json
import numpy as np
from inspect_plan import evidence,visibility,select,completion,OUT

class Inspection(unittest.TestCase):
    def test_threshold(self):
        p=dict(name="base",multi=30,cells=100,box_coverage_ABC=[.60,.60,0])
        self.assertTrue(evidence(p)["supported"])
        p["multi"]=29
        self.assertFalse(evidence(p)["supported"])

    def test_single(self):
        p=dict(name="shaft",multi=90,cells=100,box_coverage_ABC=[0,.59,1])
        self.assertFalse(evidence(p)["supported"])

    def test_depth(self):
        pts=np.array([[0,1,0],[0,2,0],[0,-1,0]],float)
        for i in range(3):
            self.assertEqual(visibility(pts,np.zeros(3),pts[0],np.arange(3)==i),int(i==0))

    def test_refusal(self):
        opts=[dict(az=0,elevation=0,visible=.8,novel_deg=30)]
        for code,reason in [("2","stop"),("0","length"),("move","stop")]:
            idx,_=select("part",opts,"",lambda *a:dict(response=code,done=True,done_reason=reason))
            self.assertIsNone(idx)

    def test_gate(self):
        parts=[dict(name="base",supported=True)]
        self.assertFalse(completion(parts,False,{"base"}))
        self.assertFalse(completion(parts,True,set()))
        self.assertTrue(completion(parts,True,{"base"}))

    def test_replay(self):
        d=json.loads((OUT/"inspection.json").read_text())
        self.assertFalse(d["complete"])
        self.assertEqual(len(d["parts"]),6)
        for p in d["parts"]:
            if not p["supported"]:
                c=p["options"][p["index"]]
                self.assertAlmostEqual(np.linalg.norm(np.subtract(c["eye_m"],c["aim_m"])),1.5,delta=.002)
                self.assertGreaterEqual(c["visible"],.25)
