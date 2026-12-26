from gait import *
from animate_walk import read
rows,meta = read(OUT)
data = np.array([list(map(float,r.values())) for r in rows])
p,q = data[:,:3],data[:,3:]
raw = np.loadtxt(BASE/"blender_trajectory/track.csv",delimiter=",",skiprows=1,usecols=(3,4,5))
assert len(rows)==1996 and np.max(np.linalg.norm(raw[:,:2]-p[:,:2],axis=1))<.090001
assert np.max(abs(np.diff(q,axis=0)))<.43
for key,i in meta["events"].items():
    assert np.allclose(p[i-1],raw[i-1])
    if key.startswith("scan"):
        assert np.allclose(data[i-1:i+71],data[i-1])
c,_,m = rig.load(Path(sys.argv[1]))
v = m["calf"][0].copy()
v[:,2]+=L
heights = []
for j,(end,side) in enumerate(LEGS.values()):
    values = []
    for angles in q[:,3*j:3*j+3]:
        a,b,k = angles
        normal = np.array([-sin(b+k)*cos(a),sin(a),cos(b+k)*cos(a)])
        values.append(H+fk(angles,side)[2]+np.min(v@normal))
    heights.append(values)
h = np.array(heights)
assert h.min()>-1e-5 and h.max()<.044
assert ((h<1e-5).sum(axis=0)>=2).all()
assert ((h>.01).sum(axis=1)>0).all()
print("PASS",h.min(),h.max(),(h>.01).sum(axis=1))
