import math
import unittest
from nav_motion import check_delta, turn_limit


class MotionTest(unittest.TestCase):
    def delta(self, x, yaw, t=100000000):
        check_delta((0,(0,0,3.14),0), (t,(x,0,yaw),0), "RIGHT", -.1, t)

    def test_wrap(self):
        self.delta(.01, -3.14)

    def test_jump(self):
        for x,yaw in [(.151,3.14),(0,2.91)]:
            with self.assertRaisesRegex(RuntimeError, "Odometry jump RIGHT.*imu_deg"):
                self.delta(x,yaw)

    def test_timestamp(self):
        self.delta(0,3.14,0)
        for t in (0,-1):
            with self.assertRaisesRegex(RuntimeError, "timestamp conflict"):
                self.delta(.01,3.14,t)

    def test_turn(self):
        for sign in (-1,1):
            for t,limit in [(0,.05),(.25,.10),(1,.16)]:
                self.assertAlmostEqual(turn_limit(sign*.24,t),sign*limit)
                self.assertAlmostEqual(turn_limit(sign*.03,t),sign*.03)
