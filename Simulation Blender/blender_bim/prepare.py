"""Run from repository root. Read only the pinned reconstruction outputs."""
import hashlib, json, sys, shutil
from pathlib import Path
import numpy as np
import ifcopenshell as ifc
import ifcopenshell.geom as geom
sys.path.insert(0,"src/scan_bim/scan_to_bim")
from export import locate, fusion, NAMES, DIGEST

RUN = Path("outputs/integrated_bim/fresh_v3819m66")
SRC = RUN/"outputs/scan_to_bim"
OUT = Path("outputs/blender_bim")

def cloud():
    scans = []
    for k in "ABC":
        with np.load(RUN/"guided_20261223_170637"/f"scan_{k}.npz",allow_pickle=False) as data:
            scans.append(locate(data)[1])
    points = np.vstack(scans)
    views = np.repeat(np.arange(3),list(map(len,scans)))
    xyz,ids,seen = fusion.pool(points,views,fusion.split(points)[0])
    params = json.loads((SRC/"P01/parameters.json").read_text())
    assert params["archive_sha256"]==DIGEST and params["cells"]==len(ids)
    assert params["unknown"]==int(sum(ids==0))
    counts = [int(sum(ids==i)) for i in range(1,7)]
    sample = []
    rng = np.random.default_rng(42)
    for i,n in enumerate(counts,1):
        group = xyz[ids==i]
        take = min(n,round(15500*n/sum(counts))+170)
        sample.append(np.column_stack((rng.permutation(group)[:take],np.full(take,i))))
    return np.vstack(sample),counts

def primitives(fit):
    parts = []
    for name,p in fit["objects"].items():
        obj = dict(name=name,owner=NAMES[p["label"]-1],center=p["center"],shape=p["shape"])
        if p["shape"]=="box":
            obj.update(size=p["size"])
        else:
            obj.update(axis=p["axis"],length=p["length"],radii=[p["radius"]]*2)
        parts.append(obj)
    for name,branch in fit["branches"].items():
        axis = np.array(branch["axis"])
        for p in branch["parts"]:
            a,b = p["start_m"],p["end_m"]
            key = name+" "+p["kind"]
            center = np.array(branch["face"])+axis*(a+b)/2
            radii = p["radii_m"][::int(axis.sum())]
            parts.append(dict(name=key,owner=key,center=center.tolist(),shape="profile",
                              axis=int(abs(axis).argmax()),length=b-a,radii=radii))
    return parts

def extract():
    OUT.mkdir(exist_ok=True,parents=True)
    cloud_data,counts = cloud()
    parts = primitives(json.loads((SRC/"geometry_refinement/fit.json").read_text()))
    transform = np.array(json.loads((SRC/"global_registration/transform.json").read_text())["local_to_hall_m"])
    file = RUN/"P01.ifc"
    model = ifc.open(str(file))
    settings = geom.settings()
    settings.set("use-world-coords",True)
    items = []
    for obj in model.by_type("IfcProduct"):
        if not obj.Representation or obj.is_a("IfcWall") or obj.is_a("IfcSlab"):
            continue
        shape = geom.create_shape(settings,obj)
        v = np.array(shape.geometry.verts).reshape(-1,3)
        v = (v-transform[:3,3])@transform[:3,:3]
        f = np.array(shape.geometry.faces).reshape(-1,3)
        assert f.min()>=0 and f.max()<len(v) and np.isfinite(v).all()
        items.append(dict(name=obj.Name,guid=obj.GlobalId,kind=obj.is_a(),verts=v.tolist(),faces=f.tolist()))
    assert len(items)==11 and len(parts)==16 and {p["owner"] for p in parts}=={o["name"] for o in items}
    assert model.schema=="IFC4"
    report = dict(parts=parts,items=items,counts=counts,labels=NAMES,transform=transform.tolist(),
                  archive=DIGEST,ifc_sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    (OUT/"geometry.json").write_text(json.dumps(report,allow_nan=False))
    np.save(OUT/"cloud.npy",cloud_data.astype("f4"))
    shutil.copyfile(file,OUT/file.name)
    print(counts,cloud_data.shape,cloud_data.min(0),cloud_data.max(0),sum(len(o["faces"]) for o in items))

if __name__=="__main__":
    extract()
