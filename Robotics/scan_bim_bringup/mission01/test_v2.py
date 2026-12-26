import math
import unittest
from types import SimpleNamespace
import xml.etree.ElementTree as ET
import numpy as np
from gait_v2 import Feedback, NOMINAL, LEGS, foothold, route_speed, attitude
from overlay_v2 import wrapper, validate
from walk_v2 import START


class TestV2(unittest.TestCase):
    def setUp(self):
        self.f = Feedback()
        self.all = np.ones(4,dtype=bool)

    def update(self,t=0.,mask=None,angles=(0.,0.),stage="line_up",p=START):
        goal = (19.85,12.85) if stage!="down" else (17.95,17.55)
        return self.f.update(t,stage,p,goal,(15.3,.32,.10),NOMINAL,
                             self.all if mask is None else mask,angles,(0.,0.))

    def test_acceleration(self):
        speeds = [self.update(i*.04)[0] for i in range(25)]
        self.assertAlmostEqual(speeds[-1],.105)
        self.assertLessEqual(max(np.diff(speeds)),.01001)

    def test_turn(self):
        v,w,_ = route_speed("cross",START,(17.,17.1),None,0.,self.all)
        self.assertEqual(v,0.)
        self.assertLess(w,0.)

    def test_heading(self):
        for dx in [-.06,.06]:
            v,w,_ = route_speed("up",(19.85+dx,15.,-math.pi/2),(19.85,12.85),True,0.,self.all)
            self.assertLess(w*dx,0.)
            self.assertGreater(v,0.)

    def test_treads(self):
        for i in range(6):
            for d in (-.04,0.,.04):
                pos = .32*i+d
                dx,lift,_ = foothold(pos,.32,.10)
                self.assertAlmostEqual(pos+dx,.32*i+.05)
                self.assertGreater(lift,.07)
        self.assertEqual(foothold(-.4,.32,.1),(0.,0.,0.))

    def test_foot_selection(self):
        a = self.update(stage="up",p=(19.85,15.51,-math.pi/2))[3]
        self.assertTrue(np.all(a[:2,1]>.075))
        self.assertTrue(np.all(a[2:4,1]==0))
        self.assertLess(a[4,0],0)

    def test_balance(self):
        c = self.update(angles=(.12,0.),stage="cross")[3]
        self.assertGreater(c[0,2],c[1,2])
        self.assertAlmostEqual(attitude(SimpleNamespace(x=math.sin(.06),y=0,z=0,w=math.cos(.06)))[0],.12)

    def test_support(self):
        self.update()
        mask = np.array([False,True,True,True])
        self.assertLess(self.update(.05,mask,stage="cross")[3][4,1],0.)
        with self.assertRaises(RuntimeError):
            self.update(.7,mask)

    def test_lost_support(self):
        self.update()
        self.assertEqual(self.update(.05,~self.all)[0],0.)
        with self.assertRaises(RuntimeError):
            self.update(.24,~self.all)

    def test_start_guard(self):
        with self.assertRaises(RuntimeError):
            self.update(mask=~self.all)

    def test_ramp(self):
        p = (17.95,15.,math.pi/2)
        _,_,_,c = self.update(stage="down",p=p,angles=(0.,.15))
        self.assertLess(c[0,2],c[2,2])
        self.assertTrue(self.update(.04,stage="down",p=(17.95,17.54,math.pi/2))[2])

    def test_sensor_config(self):
        root = ET.fromstring(wrapper("robot.xacro"))
        self.assertEqual(len(root.findall(".//sensor")),4)
        self.assertEqual(len(set(n.text for n in root.findall(".//topic"))),4)
        sdf = ET.Element("sdf")
        for leg in LEGS:
            link = ET.SubElement(sdf,"link",name=leg+"_foot_link")
            sensor = root.find(".//sensor[@name='"+leg+"_touch']")
            link.append(sensor)
            collision = ET.SubElement(link,"collision",name=sensor.findtext("contact/collision"))
        validate(ET.tostring(sdf))
        link.remove(collision)
        with self.assertRaises(RuntimeError):
            validate(ET.tostring(sdf))

    def test_nan(self):
        with self.assertRaises(RuntimeError):
            self.update(angles=(float("nan"),0.))

    def test_patch_fixture(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        import overlay_v2 as v2
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
            path = Path(temp)
            repo = path/"vendor"
            folder = repo/"champ_base"
            (folder/"src").mkdir(parents=True)
            (folder/"include").mkdir()
            (folder/"include/quadruped_controller.h").write_text("void controlLoop_();")
            (folder/"src/quadruped_controller.cpp").write_text(
                'cmd_vel_subscription_ = "cmd_vel/smooth"; geometry::Transformation target_foot_positions[4];'
                ' kinematics_.inverse(target_joint_positions, target_foot_positions); req_vel_.linear.x = msg->linear.x;')
            with patch.object(v2.subprocess,"check_output",side_effect=[v2.base.REV,""]):
                v2.build(repo,path/"stage")
            cpp = (path/"stage/src/champ_base/src/quadruped_controller.cpp").read_text()
            self.assertIn("/m01/v2/feet",cpp)
            self.assertNotIn("lift_ =",cpp)
            self.assertIn("feet_v2_.points.clear()",cpp)
            self.assertLess(cpp.index("target_foot_positions[i].X()"),cpp.index("kinematics_.inverse"))

    def test_flat_isolation(self):
        for i in range(20):
            v,w,done,c = self.update(.04*i,angles=(.07,-.03))
            self.assertTrue(0<=v<=.105)
            np.testing.assert_array_equal(c,np.zeros((5,3)))
        self.update(.81,p=(19.85,16.9,-math.pi/2))
        with self.assertRaisesRegex(RuntimeError,"Approach retreat"):
            self.update(.85,p=(19.85,17.04,-math.pi/2))
