from pathlib import Path
import sys
import statistics
from collections import Counter
from realism import region, watts, SURFACE

root = Path(__file__).resolve().parents[1]
sys.path.extend(str(root/d) for d in ("blender_hall","blender_lighting"))
import hall, lighting
rows,_ = hall.load(Path(sys.argv[1]))
_,_,vertices,faces,*_ = next(row for row in rows if row[1]=="part17")
counts = Counter()
for f in faces:
    xyz = [statistics.mean(a) for a in zip(*(vertices[i] for i in f))]
    kind = region(*xyz)
    counts[kind]+=1
    if kind==2:
        assert all(abs(vertices[i][2]-.8)<.14 for i in f)
assert len(counts)==3
assert set(SURFACE)<=lighting.FINISH.keys()
for name,(color,r,m,w) in SURFACE.items():
    assert lighting.FINISH[name][-1]>0 and .085<=r<=.915
    assert all(0<=x<=1 for x in (*color,m,w))
    if name not in ("Floor","Wall","Rubber"):
        assert r+.085+.16<=1
lights = [f"Bay {x}-{y}" for x in (4,11,18,25) for y in (4,10,16)]+["Key","Rim","Pump softbox","Pump edge"]
assert len(lights)==16 and all(watts(k)>0 for k in lights)
print(counts,sum(map(watts,lights)),len(SURFACE))
