"""Rebuild closed component meshes from metric parameters."""
from pathlib import Path
import json,sys,base64,csv
import numpy as np

def mesh(o):
    if o["shape"]=="box":
        ring=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*.5
        scale=np.array(o["size"])
        axis=2
    else:
        theta=np.arange(80)*np.pi/40
        ring=np.column_stack([np.cos(theta),np.sin(theta)])
        scale=np.array([o["radius"],o["radius"],o["length"]])
        axis=o["axis"]
    if not np.all(np.isfinite(scale)&(scale>0)):
        raise ValueError("Invalid dimensions")
    n=len(ring)
    verts=np.vstack([np.c_[ring,np.full(n,h)] for h in [-.5,.5]])*scale
    verts=np.roll(verts,axis-2,axis=1)+o["center"]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([[i,j,j+n],[i,j+n,i+n]])
    for i in range(1,n-1):
        faces.extend([[0,i+1,i],[n,n+i,n+i+1]])
    return verts,np.array(faces)

def export(path,cloud=None):
    model=json.loads(path.read_text())
    out=path.parent
    colors=["8995a8","648fe0","1fd6b2","ffa63f","f56697","a67bf6","f2e05e"]
    with (out/"assembly.obj").open("w") as obj,(out/"assembly.mtl").open("w") as mat,(out/"dimensions_mm.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["part","shape","cx","cy","cz","axis","diameter","length","size_x","size_y","size_z"])
        print("# metres, Z up\nmtllib assembly.mtl",file=obj)
        offset=1
        for o in model["objects"]:
            v,t=mesh(o)
            name=o["name"]
            color=np.array(list(bytes.fromhex(colors[o["label"]])))/255
            print("newmtl",name,file=mat)
            print("Kd",*color,file=mat)
            print("o",name,file=obj)
            print("usemtl",name,file=obj)
            np.savetxt(obj,v,fmt="v %.7f %.7f %.7f")
            np.savetxt(obj,t+offset,fmt="f %d %d %d")
            offset+=len(v)
            mm=lambda s:round(s*1000,2)
            dims=["","","",*map(mm,o["size"])] if "size" in o else ["XYZ"[o["axis"]],mm(2*o["radius"]),mm(o["length"]),"","",""]
            writer.writerow([name,o["shape"],*map(mm,o["center"]),*dims])
    if cloud is not None:
        raw=np.rint(cloud[:,:3]*1000).astype("<i2").tobytes()
        html=Path(__file__).with_name("geometry.html").read_text(encoding="utf8")
        html=html.replace("@MODEL@",json.dumps(model)).replace("@CLOUD@",base64.b64encode(raw).decode())
        (out/"viewer.html").write_text(html,encoding="utf8")

if __name__=="__main__":
    export(Path(sys.argv[1]))

