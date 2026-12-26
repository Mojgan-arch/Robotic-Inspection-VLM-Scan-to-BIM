import json
import math
import unittest
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from choices import Guide, beams, clearance, select


class Navigation(unittest.TestCase):
    def setUp(self):
        self.guide = Guide(json.loads(Path(__file__).with_name("memory.json").read_text()))
        self.start = (19.85,18.2,math.pi)
        self.r = np.full(720,10.)
        self.a = np.linspace(-math.pi,math.pi,720)

    def options(self,p=None,h=()):
        return self.guide.options(p or self.start,self.r,self.a,h)["options"]

    def test_alternatives(self):
        opt = self.options()
        self.assertIn("MOVE_FORWARD",opt)
        self.assertIn("MOVE_RIGHT14",opt)
        self.assertNotIn("CHECK",opt)

    def test_obstacle(self):
        self.r[360] = .9
        self.assertNotIn("MOVE_FORWARD",self.options())

    def test_replan(self):
        self.assertNotIn("MOVE_FORWARD",self.options(h=[dict(action="MOVE_FORWARD",outcome="obstacle")]))

    def test_last_turn(self):
        self.assertNotIn("LOOK_RIGHT",self.options(h=[dict(action="LOOK_LEFT")]))

    def test_near(self):
        self.assertIn("CHECK",self.options((4.,6.,1.4)))

    def test_sparse(self):
        s = SimpleNamespace(ranges=[1]*20,angle_min=-1,angle_increment=.1,range_min=.1,range_max=10.)
        self.assertRaises(ValueError,beams,s)
        self.assertEqual(clearance(self.r[:5],self.a[:5],0),0.)

    def test_off_corridor(self):
        self.assertRaises(RuntimeError,self.options,(4,15,0))

    def test_reject(self):
        for r in [{},dict(done=True,done_reason="stop",message={"content":'{"action":"DRIVE","cue":"invalid"}'})]:
            with self.assertRaises((ValueError,RuntimeError)):
                select(b"image",{"options":self.options()},lambda *args:r)

    def test_choices_reach_candidate_in_ideal_geometry(self):
        p = self.start
        for _ in range(35):
            c = self.guide.options(p,self.r,self.a,[])
            if "CHECK" in c["options"] and abs(c["hint_deg"])<20 and math.dist(p[:2],self.guide.target)<2.1:
                return
            opts = [z for z in c["options"].values() if "deg" in z]
            z = min(opts,key=lambda o:abs(o["deg"]-c["hint_deg"])-(5 if "metres" in o else 0))
            t = p[2]+math.radians(z["deg"])
            p = (p[0]+math.cos(t)*z.get("metres",0),p[1]+math.sin(t)*z.get("metres",0),t)
        self.fail("No path in the idealized case")

    def test_corner_from_lab(self):
        opts = self.options((1.743,17.384,-3.009))
        self.assertIn("LOOK_LEFT",opts)
        self.assertLessEqual(max(abs(v.get("deg",0)) for v in opts.values()),30)

    def test_second_station(self):
        h=[dict(action="CHECK",xy=[3.1,6.0],outcome="P-01")]
        for yaw in [1.2,.7,.2,0]:
            self.assertNotIn("CHECK",self.options((3.1,6.,yaw),h))
        self.assertAlmostEqual(self.options((3.1,6.,0),h)["MOVE_FORWARD"]["metres"],.8)
        self.assertIn("CHECK",self.options((3.8,6.,1.5),h))

    def test_exhausted(self):
        h=[dict(action="CHECK",xy=[4.76,5.85])]
        self.assertEqual(list(self.options((4.76,5.85,1.),h)),["STOP"])

    def test_inspection(self):
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"go2_inspection"))
        from onboard_io import consensus
        a=dict(tag="P-01",sha="a",camera=[0.,0.,0.],pedestal=[0.,1.,0.])
        b=dict(a,sha="b",camera=[.45,0.,0.])
        self.assertEqual(consensus([a,b]),"TAG_MATCH")
        for extra in [a,dict(b,tag=None),dict(b,camera=a["camera"]),dict(b,pedestal=[1.,1.,0.])]:
            self.assertEqual(consensus([a,extra]),"REINSPECT")
        self.assertEqual(consensus([a,b,dict(b,tag="P-02")]),"HUMAN_REVIEW")

    def test_retry_budget(self):
        import tempfile
        from choices import observe_decide
        for failures in (0,1,2,3):
            with tempfile.TemporaryDirectory() as d:
                holds,frames=[],[]
                def photo():
                    frames.append(1)
                    return (0.,0.,0.),len(frames),None,b"image"
                def mock(endpoint,body):
                    if len(frames)<=failures:
                        return dict(done=True,done_reason="length",eval_count=4096)
                    keys = body["format"]["required"]
                    self.assertEqual(keys,["action","cue"])
                    ans = {"action":"STOP","cue":"wall"}
                    return dict(done=True,done_reason="stop",message={"content":json.dumps(ans)})
                result=observe_decide(photo,lambda p,s:dict(options=self.options()),
                    lambda im,c,a:select(im,c,mock,a),lambda:holds.append(1),Path(d)/"choice_07")
                self.assertEqual(len(holds),min(failures,2))
                self.assertEqual(len(frames),min(failures+1,3))
                self.assertEqual(result is None,failures==3)
                if failures:
                    self.assertEqual(json.loads((Path(d)/"choice_07.json").read_text())["done_reason"],"length")
                if result:
                    self.assertEqual(result[1],len(frames))
                    self.assertEqual(result[3]["action"],"STOP")

    def test_guard_propagates(self):
        from choices import observe_decide
        def fail():
            raise RuntimeError("Turn drift")
        with self.assertRaisesRegex(RuntimeError,"Turn drift"):
            observe_decide(fail,None,None,None,None)

    def test_conflict(self):
        for cue in ("wall","obstacle","uncertain","free text"):
            def reply(*args):
                return dict(done=True,done_reason="stop",message=dict(content=json.dumps(dict(action="MOVE_FORWARD",cue=cue))))
            with self.assertRaises(RuntimeError):
                select(b"image",{"options":self.options()},reply)

    def test_wall_excludes_translation(self):
        import tempfile
        from choices import low_texture, observe_decide
        self.assertTrue(low_texture(np.full((480,640,3),90,np.uint8)))
        def call(image,ctx,audit):
            self.assertFalse(any(k.startswith("MOVE") for k in ctx["options"]))
            self.assertIn("LOOK_LEFT",ctx["options"])
            return dict(action="LOOK_LEFT",cue="wall")
        with tempfile.TemporaryDirectory() as d:
            observe_decide(lambda:(self.start,1,None,b"img"),
                           lambda p,s:dict(low_texture=True,options=self.options()),
                           call,None,Path(d)/"choice")

    def test_model_and_metrics(self):
        log={}
        def mock(endpoint,body):
            self.assertEqual(body["model"],"qwen3-vl:4b-instruct")
            return dict(done=True,done_reason="stop",eval_count=16,total_duration=1000,
                        message={"content":'{"action":"MOVE_FORWARD","cue":"clear_floor"}'})
        select(b"image",dict(options=self.options()),mock,log)
        self.assertEqual((log["eval_count"],log["total_duration"]),(16,1000))

    def test_no_completion_from_pair(self):
        import pilot
        from assessment import assess
        rows=[dict(tag="P-01",sha=str(x),camera=[x,0,0],pedestal=[0,0,0]) for x in [0,.5]]
        report=assess(None,rows,None)
        self.assertEqual(report["identity"],"TAG_MATCH")
        self.assertEqual(report["coverage"],"REINSPECT")

    def test_startup(self):
        import pilot,io,contextlib
        for mode in ("late","missing","stale","frozen","guard"):
            data={}
            ticks=[0]
            node=SimpleNamespace(count_publishers=lambda k:1)
            node.get_clock=lambda:SimpleNamespace(now=lambda:SimpleNamespace(nanoseconds=ticks[0]*1000000000))
            def spin(dt):
                ticks[0]+=1
                for k in ("/imu/data","/scan","/go2_scan_odom"):
                    if k=="/go2_scan_odom" and (mode=="missing" or ticks[0]<5):
                        continue
                    t=ticks[0]-(mode=="stale")
                    if mode=="frozen":
                        t=5
                    data[k]=SimpleNamespace(header=SimpleNamespace(stamp=SimpleNamespace(sec=t,nanosec=0)))
            def read():
                if mode=="guard":
                    raise RuntimeError("Excessive tilt")
                return [ticks[0]]
            with contextlib.redirect_stdout(io.StringIO()):
                args=(node,data,spin,read,io.StringIO(),lambda:ticks[0])
                if mode=="late":
                    self.assertEqual(pilot.startup(*args),7)
                else:
                    with self.assertRaisesRegex(RuntimeError,"tilt" if mode=="guard" else "timeout"):
                        pilot.startup(*args)
