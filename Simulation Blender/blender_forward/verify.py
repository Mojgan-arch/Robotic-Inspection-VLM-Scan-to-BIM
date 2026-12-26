"""Offline geometry checks for the two views and exported gait."""
from forward import *
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"blender_hall"))
import hall
from animate_walk import read
path = Path(sys.argv[1])
rows,meta = read(OUT)
data = np.array([list(map(float,r.values())) for r in rows])
p,q = data[:,:3],data[:,3:]
_,_,meshes = gait.rig.load(path)
v = meshes["calf"][0].copy()
v[:,2]+=gait.L
feet = []
for j,(_,side) in enumerate(gait.LEGS.values()):
    h = []
    for a,b,k in q[:,3*j:3*j+3]:
        normal = [-np.sin(b+k)*np.cos(a),np.sin(a),np.cos(b+k)*np.cos(a)]
        h.append(gait.H+gait.fk((a,b,k),side)[2]+np.min(v@normal))
    feet.append(h)
assert np.min(feet)>-1e-5 and (np.sum(np.array(feet)<1e-5,axis=0)>=2).all()
parts = hall.load(path)[0][:20]
tri = np.vstack([np.asarray(v)[np.asarray(f)] for _,_,v,f,*_ in parts])
tri = tri[(tri[:,:,2].min(1)<1.1)&(tri[:,:,2].max(1)>.25)]
lo,hi = tri.min(1),tri.max(1)
def blocked(o,target):
    mask = ((lo<=np.maximum(o,target))&(hi>=np.minimum(o,target))).all(1)
    a,b,c = tri[mask].transpose(1,0,2)
    d = target-o
    u,v = b-a,c-a
    h = np.cross(d,v)
    dot = lambda x,y: (x*y).sum(1)
    det = dot(u,h)
    s = o-a
    q = np.cross(s,u)
    with np.errstate(divide="ignore",invalid="ignore"):
        x,y,t = dot(s,h)/det,dot(q,d)/det,dot(q,v)/det
        return np.any((abs(det)>1e-9)&(x>=0)&(y>=0)&(x+y<=1)&(t>0)&(t<1))
hits = [i+1 for i,(x,y,a) in enumerate(p) if blocked(np.array([x-.72*np.cos(a),y-.72*np.sin(a),gait.H+.52]),np.array([x,y,gait.H]))]
print("blocked",len(hits),hits[:10],"ground",np.min(feet),np.max(feet))
assert not hits
