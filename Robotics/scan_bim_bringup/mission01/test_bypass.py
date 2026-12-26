import math
import unittest
from types import SimpleNamespace
import numpy as np
from bypass import START, PLAN, local, projected, rgb, follow


class Bypass(unittest.TestCase):
    def test_route(self):
        points = [START[:2]]+[t[1:] for t in PLAN]
        self.assertAlmostEqual(sum(math.dist(a,b) for a,b in zip(points,points[1:])),18+math.hypot(.8,3)+9.2+4.95)
        self.assertEqual([x[0] for x in PLAN],["west_return","merge","south","scan_A","scan_B","scan_C","scan_D"])
        for initial in [(0,0,0),(2,-1,.6)]:
            for goal in points:
                np.testing.assert_allclose(projected(START,initial,(*local(initial,goal),0))[:2],goal)

    def test_rgb(self):
        msg = SimpleNamespace(encoding="bgr8",height=1,width=1,step=4,data=bytes([1,2,3,0]))
        self.assertEqual(rgb(msg).tolist(),[[[3,2,1]]])

    def test_ideal_tracking(self):
        x,y,a = START
        for label,gx,gy in PLAN:
            start = x,y,a
            faces = [None]
            if label in ("west_return","south"):
                faces.append(-math.pi/2 if label=="west_return" else 0.)
            if label.startswith("scan"):
                faces.append(math.atan2(8-gy,4.5-gx))
            for face in faces:
                for _ in range(5000):
                    v,w,done = follow((x,y,a),start,(gx,gy),face)
                    if done:
                        break
                    x += .07*v*math.cos(a)
                    y += .07*v*math.sin(a)
                    a += .07*w
                self.assertTrue(done)

    def test_sides(self):
        for side in (-1,1):
            v,w,done = follow((11,18.2+.15*side,math.pi),START,PLAN[0][1:])
            self.assertGreater(w*side,.1)
            self.assertFalse(done)

    def test_bias(self):
        x,y,a = START
        for _ in range(2500):
            v,w,done = follow((x,y,a),START,PLAN[0][1:])
            if done:
                break
            x += .07*v*math.cos(a)
            y += .07*(v*math.sin(a)+.008)
            a += .07*w
            self.assertLess(abs(y-18.2),.10)
        self.assertTrue(done)

    def test_corner(self):
        from inspect_stop import reason
        pose = (1.90,18.2,math.pi)
        self.assertTrue(follow(pose,START,PLAN[0][1:])[2])
        v,w,done = follow(pose,pose,pose[:2],-math.pi/2)
        self.assertEqual(v,0.)
        self.assertGreater(w,0.)
        self.assertFalse(done)
        self.assertEqual(reason((384,50,.60,.60),False,True),"Approach blocked")
