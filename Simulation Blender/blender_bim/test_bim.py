from pathlib import Path
import numpy as np
import unittest, json, hashlib
from scene import lines,SHOTS
D = Path(__file__).resolve().parent
if not (D/"geometry.json").exists():
    D = D.parents[2]/"outputs/blender_bim"
data = json.loads((D/"geometry.json").read_text())

class TestBIM(unittest.TestCase):
    def test_cloud(self):
        points = np.load(D/"cloud.npy",allow_pickle=False)
        self.assertEqual(points.shape,(16521,4))
        self.assertTrue(np.isfinite(points).all())
        self.assertEqual(set(points[:,3]),set(range(1,7)))
    def test_fit(self):
        self.assertEqual(len(data["parts"]),16)
        errors = []
        for obj in data["items"]:
            v = np.array(obj["verts"])
            p = np.vstack([line for part in data["parts"] if part["owner"]==obj["name"] for line in lines(part)])
            errors.append(max(abs(p.min(0)-v.min(0)).max(),abs(p.max(0)-v.max(0)).max()))
        print("Max bounds delta mm",max(errors)*1000)
        self.assertLess(max(errors),.002)
    def test_export(self):
        self.assertEqual(hashlib.sha256((D/"P01.ifc").read_bytes()).hexdigest(),data["ifc_sha256"])
        self.assertEqual(len(set(x["guid"] for x in data["items"])),11)
        self.assertEqual([x[0] for x in SHOTS],[1,97,169,265])
    def test_view(self):
        xyz = np.vstack([o["verts"] for o in data["items"]])-[-.36,.5,.54]
        for theta in np.deg2rad(np.arange(-13,22)):
            x,y,z = xyz.T
            h = x*np.cos(theta)+y*np.sin(theta)
            v = ((-x*np.sin(theta)+y*np.cos(theta))*1.85+z*6)/np.hypot(6,1.85)
            self.assertLess(abs(h).max(),2.55)
            self.assertLess(v.max(),1.24)
            self.assertGreater(v.min(),-1.0)
if __name__=="__main__":
    unittest.main()

