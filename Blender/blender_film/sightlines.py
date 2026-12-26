"""Optional laptop sightline check against the archived Blender hall."""
import sys
import numpy as np
from pathlib import Path
from layout import shot
from film import ROOT,timeline
sys.path.insert(0,str(ROOT.parent/"blender_hall"))
import hall

def blocked(tris,origin,end):
    delta = np.subtract(end,origin)
    mask = ((tris.max(1)>=np.minimum(origin,end)) & (tris.min(1)<=np.maximum(origin,end))).all(1)
    a,b,c = tris[mask].transpose(1,0,2)
    e,f = b-a,c-a
    h = np.cross(delta,f)
    det = (h*e).sum(1)
    s = origin-a
    q = np.cross(s,e)
    with np.errstate(divide="ignore",invalid="ignore"):
        u,v,t = (h*s).sum(1)/det,(q@delta)/det,(f*q).sum(1)/det
    return bool(((abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<1)).any())

def check(path):
    rows,_ = hall.load(path)
    tris = np.array([[verts[i] for i in (face[0],face[j],face[j+1])]
                     for model,_,verts,faces,*_ in rows if model=="building"
                     for face in faces for j in range(1,len(face)-1)])
    poses = np.loadtxt(ROOT/"walk.csv",delimiter=",",skiprows=1)
    hits = []
    count = 0
    for n,cam,frame,label,t in timeline():
        if cam!="Rear":
            continue
        x,y = poses[frame-1]
        eye,_ = shot(label,t,x,y)
        targets = [(x,y,.26),(x,y,.42)]
        if label in ("Approach","A","C"):
            targets.extend([(3.87,7.53,.8),(5,7.5,.8),(4.5,7.42,.08)])
        for k,end in enumerate(targets):
            count += 1
            if blocked(tris,eye,end):
                hits.append((n,k))
    print("Rays",count,"blocked",len(hits),hits[:10])
    return hits

if __name__=="__main__":
    sys.exit(bool(check(Path(sys.argv[1]))))

