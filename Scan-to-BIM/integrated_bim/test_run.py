"""Run offline unit tests and optionally validate a completed delivery."""
import hashlib, json, os, re, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
import run

class Tests(unittest.TestCase):
    def setUp(self):
        self.names=list("abcdef")
        self.r=dict(tag_status="TAG_MATCH",visual_disposition="COMPLETE",
                    vlm=dict.fromkeys(self.names,"VISIBLE")|{"action":"COMPLETE"},
                    support={k:dict(supported=True) for k in self.names})

    def test_complete(self):
        self.assertTrue(run.gate(self.r,self.names))

    def test_conflict(self):
        self.r["tag_status"]="HUMAN_REVIEW"
        self.assertFalse(run.gate(self.r,self.names))

    def test_geometry(self):
        self.r["support"]["c"]["supported"]=False
        self.assertFalse(run.gate(self.r,self.names))

    def test_visual(self):
        self.r["vlm"]["a"]="UNCLEAR"
        self.assertFalse(run.gate(self.r,self.names))

    def test_input(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"onboard.zip"
            path.write_bytes(b"wrong episode")
            p=subprocess.run([sys.executable,"-B",run.__file__,path,"--recorded"],capture_output=True)
            self.assertNotEqual(p.returncode,0)
            self.assertIn(b"unchanged",p.stderr)

    @unittest.skipUnless(os.getenv("BIM_DELIVERY"),"Specify BIM_DELIVERY for integration check")
    def test_delivery(self):
        with zipfile.ZipFile(os.environ["BIM_DELIVERY"]) as z:
            self.assertIsNone(z.testzip())
            status=json.loads(z.read("status.json"))
            self.assertEqual(status["state"],"FINISHED")
            self.assertEqual(hashlib.sha256(z.read("P01.ifc")).hexdigest(),status["ifc_sha256"])
            for name in re.findall('href="([^"]+)"',z.read("index.html").decode()):
                self.assertIn(name,z.namelist())
            self.assertEqual(z.read("index.html").count(b"data:image/png;base64,"),6)

if __name__=="__main__":
    unittest.main()
