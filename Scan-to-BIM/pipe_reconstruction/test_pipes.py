import unittest
from pipes import fit, np, TARGET, verify, frame

class Tests(unittest.TestCase):
    def test_roundtrip(self):
        verify(TARGET/"P01_pipes.ifc")

    def test_frames(self):
        for d in ([-1,0,0],[0,0,1]):
            R=frame([0,0,0],d)[:3,:3]
            np.testing.assert_allclose(R.T@R,np.eye(3))
            self.assertAlmostEqual(np.linalg.det(R),1.)

    def test_sparse(self):
        with self.assertRaises(ValueError):
            fit(dict(center=[0,0,0],length=.1,radius=.17,axis=2),[np.zeros((2,3))]*3)

    def test_upper(self):
        a=np.repeat(np.arange(.005,.36,.01),40)
        r=np.select([a<.08,a<.26],[.17,.1],.15)
        q=np.c_[r,a*0,a+.05]
        result=fit(dict(center=[0,0,0],length=.1,radius=.17,axis=2),[q]*3)
        self.assertAlmostEqual(result["parts"][1]["end_m"],.26)

if __name__=="__main__":
    unittest.main()
