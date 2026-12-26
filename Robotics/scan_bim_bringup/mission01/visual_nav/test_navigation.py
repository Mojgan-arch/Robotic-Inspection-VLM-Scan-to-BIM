from types import SimpleNamespace
import unittest,math,json
import numpy as np
from policy import ACTIONS,validate,propose
from guard import accept,command,scan_state,options,wrap
from lab import png

class TestNavigation(unittest.TestCase):
    def setUp(self):
        self.scan=SimpleNamespace(ranges=np.full(720,4.),angle_min=-math.pi,
            angle_increment=math.pi/360,range_min=.45,range_max=20.)
        self.r=scan_state(self.scan)
        self.origin=(0.,0.,0.)

    def test_motion(self):
        for a,sign in [("LEFT",1),("RIGHT",-1)]:
            v,w,res=command(a,self.origin,self.origin,self.r,1.)
            self.assertEqual(v,0.)
            self.assertGreater(w*sign,0.)
            self.assertLess(command(a,self.origin,(0.,0.,sign*.59),self.r,1.)[2],.06)
        self.assertAlmostEqual(wrap(-6.28),2*math.pi-6.28)

    def test_forward(self):
        v,w,left=command("FORWARD",self.origin,(.7,.08,0.),self.r,1.)
        self.assertGreater(v,0)
        self.assertLess(w,0)
        self.assertAlmostEqual(left,.3)
        for p in [(-.2,0,0),(0,.2,0),(0,0,.4)]:
            with self.assertRaises(RuntimeError):
                command("FORWARD",self.origin,p,self.r,1.)

    def test_block(self):
        self.scan.ranges[360]=1.
        self.assertNotIn("FORWARD",options(scan_state(self.scan)))
        self.scan.ranges[360]=.48
        with self.assertRaises(RuntimeError):
            scan_state(self.scan)
        self.scan.ranges[:]=np.nan
        with self.assertRaises(RuntimeError):
            scan_state(self.scan)

    def test_reply(self):
        msg=dict(action="INSPECT",visible=True,cue="clear view")
        self.assertEqual(accept(msg,ACTIONS,None),"HOLD")
        self.assertEqual(accept(msg,ACTIONS,"HOLD"),"CANDIDATE")
        for bad in [dict(msg,action="FAST"),dict(msg,v=1),dict(msg,visible=False),dict(msg,visible="yes")]:
            with self.assertRaises(ValueError):
                validate(bad,ACTIONS)
        with self.assertRaises(ValueError):
            validate(dict(msg,action="FORWARD"),["STOP"])

    def test_png(self):
        m=SimpleNamespace(width=640,height=480,step=1920,encoding="rgb8",data=bytes(range(256))*3600)
        self.assertEqual(png(m)[:4],bytes.fromhex("89504e47"))

    def test_loop(self):
        pose=np.zeros(3)
        for desired in ["FORWARD","LEFT","FORWARD","RIGHT"]:
            def api(_,body):
                return {"done_reason":"stop","message":{"content":json.dumps(dict(
                    action=desired,visible=False,cue="synthetic test"))}}
            a=propose(api,b"synthetic",dict(allowed=options(self.r)))["action"]
            start=pose.copy()
            for _ in range(300):
                v,w,left=command(a,start,pose,self.r,1.)
                if left<.06: break
                pose+=.06*np.array([v*math.cos(pose[2]),v*math.sin(pose[2]),w])
            self.assertLess(left,.06)
        self.assertGreater(pose[1],.4)

if __name__=="__main__":
    unittest.main()

