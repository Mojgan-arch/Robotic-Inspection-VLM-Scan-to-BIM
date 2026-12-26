import sys,unittest,math
from pathlib import Path
from prepare import load,OUT,reconstruct
from animate import read,pose

class Replay(unittest.TestCase):
    def test_sources(self):
        frames,meta = reconstruct(*load(source))
        self.assertEqual(len(frames),len(rows))
        self.assertEqual(meta["events"],report["events"])
        self.assertTrue(all(tuple(a[3:6])==pose(b) for a,b in zip(frames,rows)))

    def test_stops(self):
        for k,t in report["captures"].items():
            first = report["events"][k]-1
            hold = rows[first:first+72]
            self.assertEqual(len(hold),72)
            self.assertEqual({pose(r) for r in hold},{pose(rows[first])})
            self.assertTrue(all(int(r["source_ns"])==t and r["event"]==k for r in hold))

    def test_cut(self):
        changes = [i+2 for i,(a,b) in enumerate(zip(rows,rows[1:])) if a["run"]!=b["run"]]
        self.assertEqual(changes,[report["events"]["RESUME_CUT"]])

    def test_continuity(self):
        for a,b in zip(rows,rows[1:]):
            self.assertLessEqual(int(a["source_ns"]),int(b["source_ns"]))
            self.assertLess(math.dist(pose(a)[:2],pose(b)[:2]),.15)
            self.assertLess(abs(pose(a)[2]-pose(b)[2]),.4)

if __name__=="__main__":
    source = Path(sys.argv.pop(1))
    rows,report = read(OUT)
    unittest.main()
