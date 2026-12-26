import ast, unittest
from film import ROOT
from types import SimpleNamespace as Obj

class FramingTests(unittest.TestCase):
    def test_hud(self):
        tree = ast.parse((ROOT/"render.py").read_text())
        tree.body = [f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name=="reframe"]
        ns = {}
        exec(compile(tree,"render.py","exec"),ns)
        panel = Obj(location=Obj(x=.41,y=-.21),scale=.58,users_collection=[Obj(name="06 Recorded evidence")])
        cam = Obj(data=Obj(lens=24.),children=[panel])
        for _ in range(2):
            ns["reframe"](cam)
            self.assertEqual(cam.data.lens,19)
            for before,after in zip((.41,-.21,.58),(panel.location.x,panel.location.y,panel.scale)):
                self.assertAlmostEqual(before*24,after*19)

