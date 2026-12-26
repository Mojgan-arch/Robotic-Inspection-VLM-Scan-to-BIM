"""P-01 resumed inspection to local IFC4. Run from repository root."""
import hashlib, io, json, sys, zipfile
from pathlib import Path
import numpy as np
import ifcopenshell as ifc
import ifcopenshell.geom
import ifcopenshell.validate
from ifcopenshell.api import root, unit, context, aggregate, spatial, geometry, pset
from ifcopenshell.util.element import get_psets
from ifcopenshell.util.unit import calculate_unit_scale

sys.path.insert(0,"ros2_ws/src/scan_bim_bringup/mission01/go2_inspection")
from onboard_io import locate, fusion
import parametric, solids

DIGEST="33933fab9f7ab6b075b066e6854fa55b7dc8dd4523789515da59dff2feb2841b"
OUT=Path("outputs/scan_to_bim/P01")
NAMES=fusion.NAMES[1:]

def reconstruct(source):
    raw=Path(source).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("Expected the archived P-01 continuation")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        report=json.loads(z.read("report.json"))
        if report["identity"]!="TAG_MATCH" or report["coverage"]!="COMPLETE":
            raise ValueError("Unconfirmed evidence")
        clouds=[]
        for v in "ABC":
            with np.load(io.BytesIO(z.read(f"scan_{v}.npz")),allow_pickle=False) as data:
                clouds.append(locate(data)[1])
    points=np.vstack(clouds)
    views=np.repeat(np.arange(3),list(map(len,clouds)))
    xyz,ids,seen=fusion.pool(points,views,fusion.split(points)[0])
    rng=np.random.default_rng(42)
    train,test=[],[]
    for k in range(1,7):
        q=rng.permutation(xyz[ids==k])
        n=len(q)//5
        if n<10:
            raise ValueError("Sparse component")
        train.append(q[n:])
        test.append(q[:n])
    objects=parametric.fit(train)
    metrics=parametric.evaluate(test,objects)
    model=dict(objects=objects,validation=metrics,units="m",frame="Pedestal front midpoint, top plane, Z up",
               archive_sha256=DIGEST,unknown=int(sum(ids==0)),cells=len(ids),
               shared={name:int(sum(seen[ids==k].sum(1)>=2)) for k,name in enumerate(NAMES,1)})
    return model,xyz[ids>0]

def build(model,path):
    f=ifc.file(schema="IFC4")
    def entity(kind,name):
        return root.create_entity(f,ifc_class="Ifc"+kind,name=name)
    project=entity("Project","P-01 simulated inspection")
    unit.assign_unit(f,units=[unit.add_si_unit(f,unit_type=t) for t in ("LENGTHUNIT","AREAUNIT","VOLUMEUNIT")])
    ctx=context.add_context(f,context_type="Model")
    body=context.add_context(f,context_type="Model",context_identifier="Body",target_view="MODEL_VIEW",parent=ctx)
    parent=project
    for kind,name in [("Site","Local coordinates"),("Building","Pump hall"),("BuildingStorey","Pump datum")]:
        node=entity(kind,name)
        aggregate.assign_object(f,products=[node],relating_object=parent)
        parent=node
    pump=entity("Pump","P-01")
    pump.Tag="P-01"
    spatial.assign_container(f,products=[pump],relating_structure=parent)
    geometry.edit_object_placement(f,product=pump)
    def props(obj,values):
        ps=pset.add_pset(f,product=obj,name="InspectionEvidence")
        pset.edit_pset(f,pset=ps,properties=values)
    props(pump,dict(SourceSHA256=DIGEST,Resumed=True,Views="A B C",Frame=model["frame"],
                    VisualCoverage="COMPLETE",FormalApproval=False))
    def direction(v):
        return f.createIfcDirection(tuple(map(float,v)))
    for k,name in enumerate(NAMES,1):
        part=entity("BuildingElementProxy",name)
        aggregate.assign_object(f,products=[part],relating_object=pump)
        geometry.edit_object_placement(f,product=part)
        items=[]
        for obj in model["objects"]:
            if obj["label"]!=k:
                continue
            if obj["shape"]=="box":
                x,y,h=obj["size"]
                profile=f.createIfcRectangleProfileDef("AREA",obj["name"],None,x,y)
                axis=2
            else:
                h,axis=obj["length"],obj["axis"]
                profile=f.createIfcCircleProfileDef("AREA",obj["name"],None,obj["radius"])
            normal=np.eye(3)[axis]
            start=np.array(obj["center"])-normal*h/2
            pos=f.createIfcAxis2Placement3D(f.createIfcCartesianPoint(start.tolist()),direction(normal),
                                           direction(np.eye(3)[(axis+1)%3]))
            items.append(f.createIfcExtrudedAreaSolid(profile,pos,direction([0,0,1]),h))
        rep=f.createIfcShapeRepresentation(body,"Body","SweptSolid",items)
        geometry.assign_representation(f,product=part,representation=rep)
        props(part,dict(SharedCells=model["shared"][name],P95mm=model["validation"][str(k)]["p95_mm"]))
    f.write(str(path))

def verify(path,model):
    f=ifc.open(str(path))
    logger=ifc.validate.json_logger()
    ifc.validate.validate(f,logger)
    if logger.statements or calculate_unit_scale(f)!=1:
        raise ValueError(logger.statements[:2] or "Unexpected units")
    pump,=f.by_type("IfcPump")
    parts=pump.IsDecomposedBy[0].RelatedObjects
    if len(parts)!=6 or {p.Name for p in parts}!=set(NAMES) or get_psets(pump)["InspectionEvidence"]["SourceSHA256"]!=DIGEST:
        raise ValueError("Asset or metadata mismatch")
    settings=ifc.geom.settings()
    settings.set("use-world-coords",True)
    for p in parts:
        shape=ifc.geom.create_shape(settings,p)
        actual=np.asarray(shape.geometry.verts).reshape(-1,3)
        expected=np.vstack([solids.mesh(o)[0] for o in model["objects"] if o["label"]==NAMES.index(p.Name)+1])
        for fn in (np.min,np.max):
            np.testing.assert_allclose(fn(actual,0),fn(expected,0),atol=.001,rtol=0)

if __name__=="__main__":
    model,cloud=reconstruct(sys.argv[1])
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/"P01.ifc"
    build(model,path)
    verify(path,model)
    params=OUT/"parameters.json"
    params.write_text(json.dumps(model,indent=2,allow_nan=False))
    solids.export(params,cloud)
    print(path,model["validation"]["all"])
