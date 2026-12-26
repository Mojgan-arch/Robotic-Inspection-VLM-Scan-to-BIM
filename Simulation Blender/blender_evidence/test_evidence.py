import json,struct,sys,unittest
from pathlib import Path
import numpy as np
root = Path(__file__).resolve().parent
if not (root/"evidence.json").exists():
    root = root.parents[2]/"outputs/blender_evidence"
m = json.loads((root/"evidence.json").read_text())

class Evidence(unittest.TestCase):
    def test_decisions(self):
        events = m["events"]
        self.assertEqual([e["id"] for e in events],list(range(44)))
        self.assertEqual(events[38]["source"],"choice_38_retry1")
        self.assertEqual(events[33]["frame"],m["cut"])
        self.assertEqual([e["id"] for e in events if e["outcome"]=="obstacle"],[13,16,23])
        self.assertEqual(events[0]["frame"],1)
        self.assertTrue(all(a["frame"]<b["frame"] for a,b in zip(events,events[1:])))
    def test_sensors(self):
        for s in m["scans"]:
            k = s["letter"]
            pts = np.load(root/(k+".npy"),allow_pickle=False)
            self.assertEqual(pts.shape,(s["returns"],3))
            self.assertTrue(np.all(np.linalg.norm(pts,axis=1)<=8))
            self.assertEqual(struct.unpack(">II",(root/(k+".png")).read_bytes()[16:24]),(640,480))
            self.assertLessEqual(abs(s["rgb_ns"]-s["lidar_ns"]),100000000)
    def test_timing(self):
        self.assertEqual([s["start"] for s in m["scans"]],[1604,1730,1925])
        self.assertEqual([s["end"] for s in m["scans"]],[1675,1801,1996])
        self.assertEqual([s["tag"] for s in m["scans"]],["P-01"]*3)
        self.assertFalse(m["approval"])
        self.assertEqual(m["state"],"COMPLETE")
if __name__=="__main__":
    unittest.main()
