import io, json, math, sys, unittest
from pathlib import Path
import numpy as np
import entry

parent=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(parent/("inspection_v3_1" if (parent/"inspection_v3_1").exists() else "inspection_v3")))
from navigation.choices import Guide
guide=Guide(json.loads((Path(sys.path[0])/"memory.json").read_bytes()))
saved=dict(x=2.921,y=5.613,yaw=.841,stamp_ns=757145000000)
start=(2.834,5.518,.639)
now=32966600000000


class Tests(unittest.TestCase):
    def simulate(self,live=True,block=999):
        self.sent=[]
        self.stopped=False
        self.i=0
        def read():
            self.i+=1
            r=len(self.sent)*.0075
            pose=(start[0]+r*math.cos(start[2]),start[1]+r*math.sin(start[2]),start[2])
            return pose,now+self.i*100000000,1.24 if self.i<block else .65
        def halt():
            self.stopped=True
        entry.execute(guide,saved,read,self.sent.append,halt,live,io.StringIO(),lambda:self.i*.1)

    def test_dry(self):
        self.simulate(False)
        self.assertFalse(self.sent)

    def test_stop(self):
        self.simulate()
        self.assertTrue(self.stopped and self.sent and max(self.sent)==.075)

    def test_new_obstacle(self):
        with self.assertRaises(RuntimeError):
            self.simulate(block=7)
        self.assertTrue(self.stopped)

    def test_reset(self):
        with self.assertRaises(RuntimeError):
            entry.plan(guide,saved,start,1)

    def test_drift(self):
        with self.assertRaises(RuntimeError):
            entry.motion(start,(2.81,5.41,.63),guide,.18)

    def test_near(self):
        with self.assertRaises(RuntimeError):
            entry.free(np.tile([.3,0.,0.],(700,1)))

    def test_diagnostics(self):
        for points,reason in [(np.empty((0,3)),"finite<500"),
                              (np.tile([-1.,0.,0.],(700,1)),"front<25"),
                              (np.tile([-.2,.1,1.],(700,1)),"horizontal_range<0.55")]:
            with self.assertRaisesRegex(RuntimeError,reason):
                entry.free(points)

    def test_hold(self):
        h=entry.Hold()
        clear=np.tile([1.25,0.,0.],(700,1))
        rear=clear.copy()
        rear[0]=[-.4707,.13125,-.131]
        stops=[]
        def check(p,t):
            return h.check(p,t*1000000,True,lambda: stops.append(t))
        for p,t in [(rear,0),(rear,0),(clear,100),(clear,100)]:
            self.assertIsNone(check(p,t))
        self.assertEqual(check(clear,200),1.25)
        self.assertTrue(stops)
        with self.assertRaises(RuntimeError):
            check(rear,300)

    def test_reject(self):
        p=np.tile([1.25,0.,0.],(700,1))
        for x,moving in [(.49,True),(-.42,True),(-.49,False)]:
            p[0,0]=x
            with self.assertRaises(RuntimeError):
                entry.Hold().check(p,0,moving,lambda:None)
        for t in [-1,100000000,351000000]:
            h=entry.Hold()
            h.check(p,0,True,lambda:None)
            with self.assertRaises(RuntimeError):
                h.check(p,t,True,lambda:None)
        p[1,0]=-.5
        self.assertFalse(entry.isolated_rear(p))

    def test_pair(self):
        p=np.tile([1.25,0.,0.],(700,1))
        clear=p.copy()
        p[:2]=[[-.486662,.135701,-.135375],[-.520354,.137100,-.144186]]
        stops=[]
        def check(h,q,t):
            return h.check(q,t*1000000,True,lambda:stops.append(t))
        h=entry.Hold()
        self.assertIsNone(check(h,p,0))
        self.assertEqual(stops,[0])
        self.assertIsNone(check(h,clear,100))
        self.assertEqual(check(h,clear,200),1.25)
        h=entry.Hold()
        check(h,p,0)
        with self.assertRaises(RuntimeError):
            check(h,p,100)

    def test_pair_limits(self):
        p=np.tile([1.25,0.,0.],(700,1))
        p[0]=[-.49,.1,0.]
        for other in [[-.49,.1,.041],[-.49,.12,0.],[.49,.1,0.],[-.45,.1,0.]]:
            p[1]=other
            self.assertFalse(entry.isolated_rear(p))
        p[1:3]=[[-.50,.1,0.],[-.51,.1,0.]]
        self.assertFalse(entry.isolated_rear(p))

    def test_outside(self):
        with self.assertRaises(RuntimeError):
            entry.plan(guide,saved,(2.834,5.48,.639),now)

    def test_direction(self):
        with self.assertRaises(RuntimeError):
            entry.plan(guide,saved,(2.834,5.518,.84),now)


if __name__=="__main__":
    unittest.main()
