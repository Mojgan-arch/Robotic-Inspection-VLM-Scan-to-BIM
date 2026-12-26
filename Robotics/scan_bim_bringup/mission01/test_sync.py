import unittest
import stair_sync as s
import test_terrain


class SyncTests(unittest.TestCase):
    def test_pair(self):
        for arrived in (False,True):
            events = []
            buf = [0]
            def step(dt):
                if arrived:
                    buf.append(100000000)
            msg = s.pair_scan(100000000,buf,int,step,lambda:events.append(0))
            self.assertEqual(events,[0])
            self.assertEqual(msg,100000000 if arrived else 0)

    def test_immediate(self):
        self.assertEqual(s.pair_scan(15,[15],int,self.fail,self.fail),15)

    def test_mismatch(self):
        self.assertIn("ms",s.rejection(None,None,None,None,None,21,"velodyne"))
        self.assertIn("frame",s.rejection(None,None,None,None,None,0,"unknown"))

    def test_guard(self):
        from unittest.mock import patch
        with patch.object(test_terrain,"matches",s.matches):
            test_terrain.TerrainTests("test_obstacle").debug()


    def test_first_edge(self):
        import stair_walk as old
        model = (15.3,.32,.10)
        for y in (16.1,15.51,15.30,15.11,14.95,14.25):
            args = ("up",(0,y,0),model)
            self.assertEqual(s.offsets(*args),old.offsets(*args))
        args = ("up",(0,15.64,0),model)
        a,b,d = s.offsets(*args)
        self.assertAlmostEqual(a,.082*.0575/.07)
        self.assertEqual((b,d),(0.,0.))
        self.assertLess(old.offsets(*args)[0],a)

    def test_clock_recovery(self):
        ticks = iter([100,100,101])
        events = []
        result = s.advance(100,(0,0),lambda: ((.01,0,0),0),lambda:next(ticks),
                           lambda dt:None,lambda:events.append(0))
        self.assertEqual(result[-1],101)
        self.assertEqual(events,[0,0])

    def test_clock_and_pose_failures(self):
        for tick,x,error in [(99,0,"reversed"),(100,0,"stalled"),(101,.17,"jump"),(100,.17,"jump")]:
            times = iter([0.,.76])
            with self.assertRaisesRegex(RuntimeError,error):
                s.advance(100,(0,0),lambda: ((x,0,0),0),lambda:tick,
                          lambda dt:None,lambda:None,lambda:next(times))

    def test_time_guards(self):
        self.assertEqual(s.timing_issue(0,20000000,-110000000),"")
        self.assertIn("IMU",s.timing_issue(0,20000001,0))
        self.assertIn("Odometry",s.timing_issue(0,0,-110000001))

    def test_pick_nearest(self):
        from types import SimpleNamespace as N
        q=N(x=0.,y=0.,z=0.,w=1.)
        m=N(position=N(x=0.,y=0.),orientation=q)
        samples=dict(imu=[N(t=t,orientation=q) for t in (98,120)],
                     odom=[N(t=t,pose=N(pose=m)) for t in (94,111)])
        p,a,i,o=s.align(100,samples,lambda v:v.t,(0.,0.,0.))
        self.assertEqual((i,o),(98,94))
        self.assertEqual(a,0.)
