import sys
import numpy as np
from rig import load,plan,Path,LEGS

data = load(Path(sys.argv[1]))
c,start,meshes = data
h,joints = plan(*data)
assert len(joints)==12 and len(meshes)==8
for name,(v,f) in meshes.items():
    assert len(np.unique(np.sort(f),axis=0))==len(f)
    assert (np.diff(np.sort(f),axis=1)>0).all()
for leg,(end,side) in LEGS.items():
    origin = np.array([0.,0.,h])
    rotation = np.eye(3)
    for k in ("hip","thigh","calf"):
        parent,offset,index,a,lo,hi = joints[leg+"_"+k]
        origin += rotation @ offset
        co,si = np.cos(a),np.sin(a)
        rotation = rotation @ ([[1,0,0],[0,co,-si],[0,si,co]] if index==0 else [[co,0,si],[0,1,0],[-si,0,co]])
        assert lo<a<hi
    foot = origin+rotation@[0,0,-.213]
    np.testing.assert_allclose(foot[:2],[end*.1934,side*.142],atol=1e-8)
    bottom = (meshes["calf"][0]@rotation.T+origin)[:,2].min()
    assert abs(bottom)<1e-7
    print(leg,foot,bottom)
print("PASS",sum(len(f) for v,f in meshes.values()))
