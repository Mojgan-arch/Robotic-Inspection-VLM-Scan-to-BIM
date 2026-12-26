import math
import unittest
from types import SimpleNamespace
import numpy as np
from nav_hold import rear_single, settled, recheck


class HoldTest(unittest.TestCase):
    def setUp(self):
        self.scan=SimpleNamespace(ranges=np.full(720,3.), angle_min=-math.pi,
            angle_increment=math.pi/360, range_min=.1, range_max=20.,
            header=SimpleNamespace(frame_id="velodyne"))

    def test_lab_patterns(self):
        for angle,r in [(164,.5127),(-164.5,.503),(-164.5,.5092),(164,.5053)]:
            self.scan.ranges[:]=3
            self.scan.ranges[int(360+2*angle)]=r
            self.assertTrue(rear_single(self.scan))

    def test_refuse(self):
        for j,r in [(360,.51),(180,.51),(31,.49)]:
            self.scan.ranges[:]=3
            self.scan.ranges[j]=r
            self.assertFalse(rear_single(self.scan))
        self.scan.ranges[31:33]=.51
        self.assertFalse(rear_single(self.scan))

    def test_distinct(self):
        events=[]
        seq=iter([(1,1),(1,1),(2,1),(2,2),(3,3)])
        def read():
            self.assertEqual(events[0],"stop")
            pair=next(seq)
            return pair,pair
        self.assertEqual(recheck("FORWARD","test",lambda:events.append("stop"),
                         read,lambda dt:None,(0,0)),(3,3))

    def test_stalled(self):
        times=iter([0.,.1,1.3])
        with self.assertRaisesRegex(RuntimeError,"No three"):
            settled(lambda:(None,(0,0)),lambda dt:None,(0,0),lambda:next(times))

    def test_fault(self):
        def read():
            raise RuntimeError("Still blocked")
        with self.assertRaisesRegex(RuntimeError,"Still blocked"):
            settled(read,lambda dt:None,(0,0))
