import json, tempfile, subprocess, unittest, shutil
from film import Path, ROOT, timeline, select_sources, valid, encode

class FilmTests(unittest.TestCase):
    def test_edit(self):
        rows = timeline()
        self.assertEqual([r[0] for r in rows],list(range(1,1153)))
        self.assertEqual([r[2] for r in rows[768:]],list(range(1,385)))
        self.assertTrue(all(0<=r[4]<=1 for r in rows))
        self.assertEqual([r[2] for r in rows[:768]],sorted(set(r[2] for r in rows[:768])))
        meta = json.loads((ROOT/"evidence.json").read_text())
        for s in meta["scans"]:
            actual = [r[2] for r in rows[:768] if r[3]==s["letter"] and r[2]>=s["start"]]
            self.assertEqual(actual,list(range(s["start"],s["end"]+1)))
    def test_sources(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            pair = base/"06_evidence/Replay_1"
            bim = base/"07_scan_to_bim/BIM_1"
            for folder in (pair,bim):
                folder.mkdir(parents=True)
            (pair/"Rear_VLM.blend").touch()
            with self.assertRaises(SystemExit):
                select_sources(base)
            (pair/"WholeHall_VLM.blend").touch()
            (bim/"P01_Reconstruction.blend").touch()
            self.assertEqual(len(select_sources(base)),3)
    def test_encode(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=1920x1080:rate=24",
                            "-frames:v","5",str(out/"%04d.png")],check=True)
            encode(out,5,1920)
            last = out/"0005.png"
            last.write_bytes(last.read_bytes()[:-10])
            self.assertFalse(valid(last,1920))
            with self.assertRaises(ValueError):
                encode(out,5,1920)

if __name__=="__main__":
    unittest.main()
