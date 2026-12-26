import unittest
import numpy as np
from explore_grid import plan, observed


class TestExplorer(unittest.TestCase):
    def setUp(self):
        self.g = np.zeros((90,90),int)
        self.g[:,70:] = -1
        self.g[41,48:50] = -1
        self.seen = np.zeros_like(self.g,bool)
        self.seen[41,48:50] = True

    def route(self):
        return plan(self.g,(40,40),.05,self.seen,[],0)[0]

    def test_holes(self):
        self.assertTrue(self.route())
        self.assertEqual(self.g[41,48],-1)
        self.seen[:] = False
        self.assertFalse(self.route())

    def test_wall(self):
        self.g[:,52] = 100
        self.assertFalse(self.route())

    def test_cost(self):
        self.g[41,48] = 1
        self.assertFalse(self.route())

    def test_unknown(self):
        self.g[:] = -1
        self.seen[:] = True
        self.assertFalse(self.route())

    def test_occlusion(self):
        self.g[40,44] = 100
        m = observed(self.g.shape,(40.5,40.5),np.array([0.]),np.array([2.]),.05,self.g)
        self.assertFalse(m[40,48])

    def test_trace(self):
        m = observed(self.g.shape,(40.5,40.5),np.array([0.,1.]),np.array([1.,np.inf]),.05)
        self.assertTrue(m[40,50])
        self.assertFalse(m[40,59])
        self.assertFalse(m[45,44])


if __name__ == "__main__":
    unittest.main()
