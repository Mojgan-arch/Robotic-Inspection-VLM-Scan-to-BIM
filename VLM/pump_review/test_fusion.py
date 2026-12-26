import unittest
import numpy as np
from fusion import pool,vote,overlap

class FusionTests(unittest.TestCase):
    def test_equal_view_weight_and_tie(self):
        points=np.array([[.001,0,0],[.001,0,0],[.009,0,0]])
        p,k,s=pool(points,np.array([0,0,1]),np.array([2,2,3]))
        self.assertAlmostEqual(p[0,0],.005)
        self.assertEqual(k[0],0)
        self.assertEqual(s.sum(),2)

    def test_majority(self):
        p,k,s=pool(np.zeros((3,3)),np.arange(3),np.array([2,3,3]))
        self.assertEqual(k[0],3)

    def test_half_open(self):
        a=vote([dict(name="shaft",bbox_2d=[0,0,500,500])],np.array([[319,239],[320,240]]),np.array([4,4]))
        self.assertEqual(a[4],.5)
        self.assertEqual(a[3],0)

    def test_grid(self):
        a=np.array([[.01,0,0]])
        self.assertEqual(overlap([a,a,-a]),[1,0,0])

if __name__=="__main__":
    unittest.main()
