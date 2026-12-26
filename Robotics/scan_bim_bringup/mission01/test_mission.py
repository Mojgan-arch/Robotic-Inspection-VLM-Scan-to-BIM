import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from route import OUT, STAIRS, BACK, projected, steer
from prepare import configure
from observe import pose


class MissionTests(unittest.TestCase):
    def test_order(self):
        names = [p[0] for p in OUT+STAIRS+BACK]
        self.assertEqual(names[3:7],["line_up","up","cross","down"])
        self.assertEqual(names[-4:],["scan_A","scan_B","scan_C","scan_D"])

    def test_reverse_heading(self):
        self.assertEqual(steer((0,0,0),(-1,0))[0],0.)

    def test_frame(self):
        x,y,a = projected((1,2,-math.pi/2),(2,0,0),(3,0,0))
        self.assertAlmostEqual(x,1)
        self.assertAlmostEqual(y,1)

    def test_kinematic(self):
        for start,path in [((2.,6.,0.),OUT+STAIRS+BACK),((19.85,16.3,-math.pi/2),STAIRS)]:
            p = start
            for label,x,y in path:
                for step in range(5000):
                    v,w,done = steer(p,(x,y),label in ("up","down","cross"))
                    if done:
                        break
                    p = (p[0]+v*.08*math.cos(p[2]),p[1]+v*.08*math.sin(p[2]),p[2]+w*.08)
                self.assertTrue(done,label)

    def test_vendor(self):
        with TemporaryDirectory() as d:
            text = 'gait_config = os.path.join(unitree_go2_sim, "config/gait/gait.yaml")'
            configure(text,{"/**":{"ros__parameters":{"gait":{"swing_height":.04}}}},Path(d))
            self.assertIn("0.135",(Path(d)/"trial.yaml").read_text())

    def test_eval(self):
        self.assertEqual(pose("RPY (rad) ]:\n [1.000 2.000 0.84]"),(1,2,.84))


if __name__=="__main__":
    unittest.main()
