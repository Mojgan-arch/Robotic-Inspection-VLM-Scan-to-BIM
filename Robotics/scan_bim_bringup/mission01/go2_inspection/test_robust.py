import unittest
import numpy as np
from robust import ensemble, passed, summarize


class RobustTests(unittest.TestCase):
    def setUp(self):
        self.ok = dict(cells=30,shared=.30)
        self.bad = dict(cells=29,shared=.90)

    def test_strict_majority(self):
        self.assertFalse(summarize([self.ok,self.bad]*32,self.ok)["supported"])
        self.assertTrue(summarize([self.ok]*33+[self.bad]*31,self.ok)["supported"])

    def test_center_required(self):
        self.assertFalse(summarize([self.ok]*63+[self.bad],self.bad)["supported"])

    def test_incomplete(self):
        self.assertRaises(ValueError,summarize,[self.ok]*63,self.ok)

    def test_boundary(self):
        self.assertTrue(passed(self.ok))
        self.assertFalse(passed(dict(cells=200,shared=.2999)))

    def test_three_views(self):
        self.assertRaises(ValueError,ensemble,np.zeros((2,3)),[0,1],[1,1])

    def test_plane_split(self):
        p = np.zeros((90,3))
        p[:,0] = np.tile(np.arange(30)*.03,3)
        p[:,1] = np.repeat([-.00001,.00001,.00001],30)
        p[:,2] = np.repeat([-.00001,-.00001,.00001],30)
        before = p.copy()
        summary,trials = ensemble(p,np.repeat([0,1,2],30),np.ones(90,dtype=int))
        np.testing.assert_array_equal(p,before)
        self.assertEqual(len(trials),64)
        self.assertEqual(summary["base"]["original"]["shared"],0)
        self.assertTrue(summary["base"]["supported"])
        self.assertFalse(summary["drive_housing"]["supported"])
