import csv, unittest
from itertools import product
from math import hypot
from film import ROOT,timeline,Path
from layout import shot

def project(eye,target,p):
    x,y,z = [a-b for a,b in zip(target,eye)]
    h = hypot(x,y)
    d = hypot(h,z)
    a,b,c = [a-b for a,b in zip(p,eye)]
    depth = (x*a+y*b+z*c)/d
    assert depth>0
    k = 19/(36*depth)
    return k*(y*a-x*b)/h,k*(h*c-z*(x*a+y*b)/h)/d

class Layout(unittest.TestCase):
    def test_bounds(self):
        with (ROOT/"walk.csv").open() as f:
            poses = list(csv.DictReader(f))
        bounds = {}
        for n,cam,frame,label,t in timeline():
            if cam!="Rear":
                continue
            row = poses[frame-1]
            x,y = float(row["x"]),float(row["y"])
            eye,target = shot(label,t,x,y)
            groups = {"robot":((x-.46,x+.46),(y-.46,y+.46),(0,.55))}
            if label in ("Approach","A","C"):
                groups["pump"] = ((3.18,5.82),(7.48,8.52),(0,1.46))
            for kind,box in groups.items():
                points = [project(eye,target,p) for p in product(*box)]
                bounds.setdefault((label,kind),[]).extend(points)
        for key,points in bounds.items():
            u,v = zip(*points)
            print(key,*[round(a,4) for a in (min(u),max(u),min(v),max(v))])
            self.assertLess(max(map(abs,u)),.46)
            self.assertGreater(min(v),-.192)
            self.assertLess(max(v),.17)
            self.assertFalse(any(x>.23 and y>.08 for x,y in points))

