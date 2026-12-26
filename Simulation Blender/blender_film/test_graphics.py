import ast, json, unittest
from types import SimpleNamespace
import numpy as np
from film import ROOT,timeline

class GraphicsTests(unittest.TestCase):
    def test_points(self):
        tree = ast.parse((ROOT/"graphics.py").read_text())
        tree.body = [f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name=="returns"]
        ns = {"np":np}
        exec(compile(tree,"graphics.py","exec"),ns)
        class Verts:
            def __len__(self): return len(values)
            def foreach_get(self,key,out): out[:] = values.ravel()
            def foreach_set(self,key,data): values[:] = data.reshape(-1,3)
        obj = SimpleNamespace(data=SimpleNamespace(vertices=Verts(),materials=[None],update=lambda:None))
        for letter in "ABC":
            src = ROOT.parents[2]/"outputs/blender_evidence"/(letter+".npy")
            if not src.exists():
                src = ROOT/(letter+".npy")
            centers = np.load(src,allow_pickle=False)
            values = (centers[:,None,:]+.009*np.vstack([np.eye(3),-np.eye(3)])).reshape(-1,3)
            ns["returns"](obj,"cyan",2.25)
            np.testing.assert_allclose(values.reshape(-1,6,3).mean(1),centers,atol=2e-6)
            self.assertAlmostEqual(np.linalg.norm(values[0]-centers[0]),.02025,places=5)

    def test_mount(self):
        from layout import shot
        from test_layout import project
        from math import cos,sin
        poses = np.loadtxt(ROOT/"poses.csv",delimiter=",",skiprows=1)
        count = 0
        for n,cam,f,label,t in timeline():
            if label not in ("A","C") or f<1925 and label=="C":
                continue
            x,y,h = poses[f-1]
            p = (x+.28*cos(h),y+.28*sin(h),.26122348+.062)
            eye,target = shot(label,t,x,y)
            self.assertGreater((eye[0]-p[0])*cos(h)+(eye[1]-p[1])*sin(h),0)
            u,v = project(eye,target,p)
            self.assertTrue(-.45<u<.20 and -.17<v<.04)
            count += 1
        self.assertEqual(count,144)
