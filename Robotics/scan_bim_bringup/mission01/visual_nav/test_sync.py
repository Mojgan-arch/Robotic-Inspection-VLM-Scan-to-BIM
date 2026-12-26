import unittest
from nav_sync import Skew, synchronized


class TestTiming(unittest.TestCase):
    def check_sequence(self, *values):
        queue = iter(values)
        self.stops = []
        t = [0.]
        def read():
            v = next(queue, Skew(10, {"scan": 1}))
            if isinstance(v, Exception):
                raise v
            return None, None, v
        return synchronized(read, lambda: self.stops.append(True),
                            lambda dt: t.__setitem__(0, t[0]+dt), lambda: t[0])

    def test_recovery(self):
        self.assertEqual(self.check_sequence(Skew(10, {}), 10, 11)[2], 11)
        self.assertEqual(self.stops, [True])

    def test_timeout(self):
        with self.assertRaisesRegex(RuntimeError, "SYNC timeout"):
            self.check_sequence()

    def test_rollback(self):
        with self.assertRaisesRegex(RuntimeError, "Clock rollback"):
            self.check_sequence(Skew(10, {}), 9)

    def test_hard_fault(self):
        with self.assertRaisesRegex(RuntimeError, "IMU"):
            self.check_sequence(Skew(10, {}), RuntimeError("IMU"))
