import unittest
from refine import height,tangent,np

class Geometry(unittest.TestCase):
    def test_tangent(self):
        x=np.arange(.4,1.05,.01)
        y=.5-np.sqrt(.5**2-np.maximum(x-.72,0)**2)
        self.assertAlmostEqual(tangent(x,y)[1],.72,places=5)

    def test_no_bend(self):
        with self.assertRaises(ValueError):
            tangent(np.linspace(0,1,100),np.zeros(100))

    def test_edge(self):
        z=np.r_[np.linspace(.006,.17,500),np.linspace(.2,.21,100)]
        q=np.c_[z*0,z*0,z]
        self.assertAlmostEqual(height(q,dict(center=[0,.2,.11],size=[1,.4,.22])),.17,places=2)

    def test_unbroken(self):
        z=np.linspace(.006,.22,500)
        with self.assertRaises(ValueError):
            height(np.c_[z*0,z*0,z],dict(center=[0,.2,.11],size=[1,.4,.22]))

if __name__=="__main__":
    unittest.main()
