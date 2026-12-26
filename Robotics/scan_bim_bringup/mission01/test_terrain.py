import math
import unittest
from types import SimpleNamespace
import numpy as np
from stair_walk import offsets, matches, register, START, STAIRS, projected
from terrain_overlay import patch


class TerrainTests(unittest.TestCase):
    def setUp(self):
        self.model = (15.3,.32,.10)

    def test_schedule(self):
        a,b,c = offsets("up",(0,15.51,0),self.model)
        self.assertGreater(a,.08)
        self.assertEqual((b,c),(0.,0.))
        self.assertGreater(offsets("up",(0,15.11,0),self.model)[1],.08)
        self.assertEqual(offsets("up",START,self.model),(0.,0.,0.))
        self.assertEqual(offsets("cross",(0,12.85,0),self.model),(0.,0.,0.))
        self.assertAlmostEqual(offsets("down",(0,15.,0),self.model)[2],.019)
        self.assertEqual(offsets("down",(0,17.4,0),self.model)[2],0.)

    def test_obstacle(self):
        scan = SimpleNamespace(ranges=[.50],angle_min=0.,angle_increment=.01)
        pose = (19.85,15.64,0)
        cloud = np.array([[.70,0.,-.04]])
        self.assertTrue(matches(scan,cloud,pose,self.model,0.))
        for bad in [np.empty((0,3)),np.array([[.7,0.,.20]]),np.array([[.71,.12,-.04]])]:
            self.assertFalse(matches(scan,bad,pose,self.model,0.))
        scan.angle_min = 1.
        scan.ranges = [.455]
        self.assertFalse(matches(scan,cloud,pose,self.model,0.))

    def test_flat(self):
        self.assertIsNone(register(np.zeros((500,3)),START))

    def test_route(self):
        for _,x,y in STAIRS:
            origin = (0.,0.,0.)
            raw = projected(origin,START,(x,y,0.))
            np.testing.assert_allclose(projected(START,origin,raw)[:2],[x,y])

    def test_patch(self):
        self.assertEqual(patch("aa bb","bb","cc"),"aa cc")
        for text in ["","bb bb"]:
            with self.assertRaises(ValueError):
                patch(text,"bb","cc")


if __name__=="__main__":
    unittest.main()
