"""Register the local pump against surveyed hall planes in metres."""
import sys, zipfile, io, json, hashlib
from pathlib import Path
import numpy as np
import ifcopenshell as ifc
import ifcopenshell.geom
import ifcopenshell.validate
from ifcopenshell.api import root, spatial, geometry, pset
from ifcopenshell.util.element import get_psets
from ifcopenshell.util.unit import calculate_unit_scale
sys.path.insert(0,"src/scan_bim/scan_to_bim")
from export import DIGEST, OUT, fusion, locate
from review import project

DEST=OUT.parent/"global_registration"
HALL=Path("industrial_environment/reference_ifc/hall_v07.ifc")

def world(p,pose):
    x,y,z,w=pose[3:]
    s=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return p@(np.eye(3)+2*w*s+2*s@s).T+pose[:3]

def local_lidar(a):
    _,aligned,_,_,_=locate(a)
    xyz=a["d455_points"].astype(float)
    uv=project(xyz,a["K"])
    r,g,b=a["d455_image"].reshape(480,640,3)[uv[:,1],uv[:,0]].T.astype(float)
    mask=(g>.51*r)&(r>1.3*g)&(g>1.15*b)&(b>.22*g)&(xyz[:,0]<3.6)
    check,R,t=fusion.align(world(xyz[mask],a["d455_points_pose"]))
    np.testing.assert_allclose(check,aligned)
    key="velodyne_points_points"
    if str(a[key+"_frame"])!="velodyne" or abs(int(a[key+"_stamp_ns"])-int(a["d455_points_stamp_ns"]))>100000000:
        raise ValueError("Invalid stationary lidar association")
    q=world(a[key],a[key+"_pose"])@R.T-t
    return q[np.isfinite(q).all(1)]

def bounds(o):
    settings=ifc.geom.settings()
    settings.set("use-world-coords",True)
    shape=ifc.geom.create_shape(settings,o)
    p=np.asarray(shape.geometry.verts).reshape(-1,3)
    return np.array([p.min(0),p.max(0)])

def planes(q):
    def peak(axis,mask):
        p=q[mask]
        if len(p)<100:
            raise ValueError("Insufficient control returns")
        bins,count=np.unique(np.rint(p[:,axis]/.05),return_counts=True)
        a=p[abs(p[:,axis]-bins[count.argmax()]*.05)<.09]
        if len(a)<100 or np.ptp(a[:,1 if axis==0 else 0])<2:
            raise ValueError("Insufficient control span")
        return a
    x,y,z=q.T
    west,south,floor=peak(0,x<-2),peak(1,y<-2),peak(2,z<-.05)
    # A level floor fixes pitch and roll. Estimate yaw from the two walls.
    slopes=[np.polyfit(west[:,1],west[:,0],1)[0],-np.polyfit(south[:,0],south[:,1],1)[0]]
    if max(map(abs,slopes))>.035 or np.ptp(slopes)>.01:
        raise ValueError("Wall directions inconsistent")
    return (west,south,floor),float(np.arctan(np.mean(slopes)))

def rotation(yaw):
    c,s=np.cos(yaw),np.sin(yaw)
    return np.array([[c,-s,0],[s,c,0],[0,0,1.]])

def solve(scans,control):
    fits=[planes(q) for q in scans]
    R=rotation(np.median([a for _,a in fits]))
    offsets=np.array([control-[np.median(p@R[i]) for i,p in enumerate(parts)] for parts,_ in fits])
    t=np.median(offsets,axis=0)
    if not np.isfinite(offsets).all() or np.max(np.linalg.norm(offsets-t,axis=1))>.05:
        raise ValueError("View disagreement")
    T=np.eye(4)
    T[:3,:3],T[:3,3]=R,t
    return T,offsets

def run(source):
    raw=Path(source).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("Unexpected capture")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        scans=[local_lidar(np.load(io.BytesIO(z.read(f"scan_{v}.npz")),allow_pickle=False)) for v in "ABC"]
    hall=ifc.open(str(HALL))
    shell={o.Name:bounds(o) for kind in ("IfcWall","IfcSlab") for o in hall.by_type(kind)
           if o.Name in ("West","South","East","North","Floor")}
    control=np.array([shell[n][1,i] for i,n in enumerate(("West","South","Floor"))])
    T,offsets=solve(scans,control)
    # Evaluate a disjoint surface only after fixing the transform.
    errors=[]
    for q in scans:
        x=q@T[0,:3]+T[0,3]
        e=x[x>shell["East"][0,0]-.5]-shell["East"][0,0]
        if len(e)<50 or abs(np.median(e))>.1:
            raise ValueError("East wall check failed")
        errors.extend(e.tolist())
    f=ifc.open(str(OUT/"P01.ifc"))
    pump,=f.by_type("IfcPump")
    if calculate_unit_scale(f)!=1 or get_psets(pump)["InspectionEvidence"]["SourceSHA256"]!=DIGEST:
        raise ValueError("Local model mismatch")
    parts=pump.IsDecomposedBy[0].RelatedObjects
    expected={p.Name:bounds(p).mean(0)@T[:3,:3].T+T[:3,3] for p in parts}
    geometry.edit_object_placement(f,product=pump,matrix=T.copy(),should_transform_children=True)
    stats=dict(local_to_hall_m=T.tolist(),view_origins_m=offsets.tolist(),east_points=len(errors),
               east_median_abs_mm=float(np.median(np.abs(errors))*1000),
               east_p95_abs_mm=float(np.percentile(np.abs(errors),95)*1000),archive_sha256=DIGEST)
    ps=pset.add_pset(f,product=pump,name="HallRegistration")
    pset.edit_pset(f,pset=ps,properties=dict(Frame="hall_v07 metres",Controls="West South Floor",EastP95mm=stats["east_p95_abs_mm"]))
    DEST.mkdir(parents=True,exist_ok=True)
    storey,=f.by_type("IfcBuildingStorey")
    storey.Name="Hall floor"
    body=next(c for c in f.by_type("IfcGeometricRepresentationSubContext") if c.ContextIdentifier=="Body")
    for name,(lo,hi) in shell.items():
        obj=root.create_entity(f,ifc_class="IfcSlab" if name=="Floor" else "IfcWall",name=name)
        spatial.assign_container(f,products=[obj],relating_structure=storey)
        x,y,h=hi-lo
        rep=geometry.add_wall_representation(f,context=body,length=x,thickness=y,height=h)
        geometry.assign_representation(f,product=obj,representation=rep)
        M=np.eye(4)
        M[:3,3]=lo
        geometry.edit_object_placement(f,product=obj,matrix=M)
    dest=DEST/"Hall_P01.ifc"
    f.write(str(dest))
    check=ifc.open(str(dest))
    logger=ifc.validate.json_logger()
    ifc.validate.validate(check,logger)
    if logger.statements:
        raise ValueError(logger.statements[:1])
    children=check.by_type("IfcPump")[0].IsDecomposedBy[0].RelatedObjects
    if len(children)!=6:
        raise ValueError("Missing parts")
    for p in children:
        np.testing.assert_allclose(bounds(p).mean(0),expected[p.Name],atol=.001,rtol=0)
    (DEST/"transform.json").write_text(json.dumps(stats,indent=2,allow_nan=False))
    print(stats)

if __name__=="__main__":
    run(sys.argv[1])
