import unittest
from register import np, solve, rotation

class Registration(unittest.TestCase):
    def setUp(self):
        self.control=np.array([.2,.2,0.])
        self.origin=np.array([4.5,7.5,.16])
        x,y=np.meshgrid(np.linspace(1,12,30),np.linspace(1,10,30))
        x,y=x.ravel(),y.ravel()
        p=np.vstack([np.c_[x*0+.2,y,x/4],np.c_[x,y*0+.2,y/4],np.c_[x,y,x*0]])
        self.q=(p-self.origin)@rotation(.001)

    def test_known(self):
        T,_=solve([self.q]*3,self.control)
        np.testing.assert_allclose(T[:3,3],self.origin,atol=1e-6)
        np.testing.assert_allclose(T[:3,:3],rotation(.001),atol=1e-6)

    def test_sparse(self):
        with self.assertRaises(ValueError):
            solve([self.q[:20]]*3,self.control)

    def test_conflict(self):
        with self.assertRaises(ValueError):
            solve([self.q,self.q,self.q+[.12,0,0]],self.control)

if __name__=="__main__":
    unittest.main()
