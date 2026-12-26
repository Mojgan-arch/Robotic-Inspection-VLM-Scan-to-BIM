import unittest
from types import SimpleNamespace
import numpy as np
from guard import scan_state, options
from laser_check import LaserFault, restrict


class LaserTest(unittest.TestCase):
    def setUp(self):
        self.scan=SimpleNamespace(ranges=np.full(360,3.), angle_min=-np.pi,
            angle_increment=np.pi/180,range_min=.1,range_max=10.)

    def test_sparse(self):
        self.scan.ranges[:]=np.inf
        with self.assertRaisesRegex(LaserFault,"SPARSE .*valid=0/360"):
            scan_state(self.scan)

    def test_side(self):
        self.scan.ranges[90]=.54
        with self.assertRaisesRegex(LaserFault,"NEAR .*angle_deg=-90"):
            scan_state(self.scan)

    def test_both(self):
        self.scan.ranges[:]=np.nan
        self.scan.ranges[180]=.49
        with self.assertRaisesRegex(LaserFault,"SPARSE.*NEAR"):
            scan_state(self.scan)

    def test_restrict(self):
        ctx=dict(allowed=options(scan_state(self.scan)),mode="")
        self.assertIn("FORWARD",ctx["allowed"])
        restrict(ctx)
        self.assertNotIn("FORWARD",ctx["allowed"])
        self.assertIn("STOP",ctx["allowed"])
