import unittest,json
from collections import Counter
import numpy as np
from parametric import OUT,circle,distance
from solids import mesh

class Tests(unittest.TestCase):
    def test_partial(self):
        t=np.linspace(-1,1,100)
        c,r=circle(.3*np.c_[np.cos(t),np.sin(t)]+[.5,.64])
        np.testing.assert_allclose(c,[.5,.64])
        self.assertAlmostEqual(r,.3)

    def test_degenerate(self):
        with self.assertRaises(ValueError):
            circle(np.ones((40,2)))

    def test_distance(self):
        o=dict(shape="cylinder",axis=0,center=[0,0,0],radius=1,length=2)
        np.testing.assert_allclose(distance(np.array([[0,1,0],[2,2,0],[0,0,0]]),o),[0,np.sqrt(2),1])

    def test_closed(self):
        objects=json.loads((OUT/"parameters.json").read_text())["objects"]
        self.assertEqual(len(objects),11)
        for o in objects:
            v,f=mesh(o)
            edges=Counter((i,j) for face in f for i,j in zip(face,np.roll(face,-1)))
            self.assertTrue(all(edges[j,i]==n==1 for (i,j),n in edges.items()))
            a,b,c=v[f].transpose(1,0,2)
            self.assertGreater((a*np.cross(b,c)).sum(),0)
            np.testing.assert_allclose(distance(v,o),0,atol=1e-10)

if __name__=="__main__":
    unittest.main()
