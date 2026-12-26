"""Run from the repository with the pinned ZIP path as first argument."""
import sys
from pathlib import Path
import numpy as np
from lighting import GROUPS,HALL,FINISH,VIEWS
base = Path(__file__).resolve().parent.parent
sys.path.extend(str(base/k) for k in ("blender_hall","blender_go2"))
import hall,rig

def obstruction(rows,eye,target):
    d = np.subtract(target,eye)
    hits = []
    for _,name,vertices,faces,*rest in rows[:20]:
        a,b,c = np.asarray(vertices)[np.asarray(faces)].transpose(1,0,2)
        u,v = b-a,c-a
        h = np.cross(d,v)
        dot = lambda x,y: np.sum(x*y,axis=1)
        det = dot(u,h)
        s = eye-a
        q = np.cross(s,u)
        with np.errstate(divide="ignore",invalid="ignore"):
            x,y,t = dot(s,h)/det,dot(q,d)/det,dot(q,v)/det
            if np.any((abs(det)>1e-10)&(x>=0)&(y>=0)&(x+y<=1)&(t>0)&(t<1)):
                hits.append(name)
    return hits

if __name__=="__main__":
    path = Path(sys.argv[1])
    rows,_ = hall.load(path)
    _,_,meshes = rig.load(path)
    assert set(meshes)==set(GROUPS)
    for k,(_,f) in meshes.items():
        assert sum(n for _,n in GROUPS[k])==len(f)
        assert all(m in FINISH for m,n in GROUPS[k])
    assert {r[1] for r in rows[:20]}=={f"part{i:02d}" for i in HALL}
    assert set(HALL.values())<=set(FINISH)
    eye = VIEWS["Pump detail"][0]
    for pos in [(6,4,1.8),eye]:
        print(pos,obstruction(rows,pos,(4.5,7.48,.08)))
    for x in (4.26,4.5,4.74):
        for z in (.015,.08,.145):
            assert not obstruction(rows,eye,(x,7.48,z))
    print("PASS",len(FINISH),len(HALL),len(GROUPS))
    assert not obstruction(rows,*VIEWS["Hall interior"][:2])
