import hashlib,unittest,tempfile
from pathlib import Path
from experiment import ARMS,payload
from score import paired,screens
from readiness import PARTS,assess
from report import gate_replay

class TestStudy(unittest.TestCase):
    def setUp(self):
        self.rows=[dict(view="A",arm=a,sha256="abc",seconds=1,code=1) for a in ARMS]

    def test_isolate(self):
        for a in ARMS:
            text=payload(b"img",{"secret":"probe"},a)["prompt"]
            self.assertEqual("probe" in text,a in ("memory","both"))
            self.assertEqual("shared base" in text,a in ("reason","both"))

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            paired(self.rows+self.rows[:1],{"A":1})

    def test_changed_image(self):
        self.rows[0]["sha256"]="x"
        with self.assertRaises(ValueError):
            paired(self.rows,{"A":1})

    def test_invalid_is_failure(self):
        self.rows[0]["code"]=None
        results,effects=paired(self.rows,{"A":1})
        self.assertEqual(results["image"]["correct"],0)
        self.assertEqual(effects["memory_off_reason"],100)

    def test_leave_out(self):
        result=screens([dict(name="x",boxes=[.6,.59,.6],overlap=.30)])
        self.assertEqual(result["leave_out"],dict(A=[],B=["x"],C=[]))

    def test_no_premature_completion(self):
        parts=[dict(name=k,supported=True) for k in PARTS]
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"test").write_bytes(b"fixture")
            item=dict(asset="Pump 01",episode="test",reviewer="fixture",approved=True,
                      file="test",sha256=hashlib.sha256(b"fixture").hexdigest(),kind="readable_tag")
            self.assertFalse(assess(parts,[item],root,"test")["complete"])
            rec=[item]+[dict(item,kind="component_review",part=k) for k in PARTS]
            self.assertTrue(assess(parts,rec,root,"test")["complete"])
            parts[0]["supported"]=False
            self.assertFalse(assess(parts,rec,root,"test")["complete"])
            (root/"test").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                assess(parts,rec,root,"test")

    def test_gate(self):
        ref=dict(preflight=0,A=1,B=2,C=2)
        self.assertEqual(gate_replay(ref,True)["correct"],4)
        self.assertEqual(gate_replay(ref,False)["correct"],2)
