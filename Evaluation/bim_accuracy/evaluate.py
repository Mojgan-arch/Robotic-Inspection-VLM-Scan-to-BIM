"""Read-only comparison of P-01 IFC4 envelopes. Reference stays in evaluation."""
from pathlib import Path
import csv, hashlib, json
import numpy as np
import ifcopenshell as ifc
from ifcopenshell.util.placement import get_local_placement as placement, get_axis2placement
from ifcopenshell.util.system import get_ports
from ifcopenshell.util.unit import calculate_unit_scale

REF=Path("industrial_environment/reference_ifc/hall_v07.ifc")
REC=Path("outputs/scan_to_bim/pipe_reconstruction/P01_pipes.ifc")
OUT=Path("outputs/evaluation/bim_accuracy")
# Stable v07 solid order documented in equipment.solids.
NAMES="base drive_foot drive_saddle drive_housing shaft_candidate pump_casing casing_foot side_neck side_rim upper_neck upper_rim".split()
MATCH={"P-01":"P-01","P-01-Flange":"Side FLANGE","P-01-Reducer":"Side TRANSITION",
       "P-01-Tail":"Side RIGIDSEGMENT","D-P-01-Flange":"Upper FLANGE","D-P-01-Stub":"Upper RIGIDSEGMENT"}

def extract(f,reference):
    if calculate_unit_scale(f)!=1:
        raise ValueError("Expected metre units")
    objects={}
    for key,name in MATCH.items():
        obj,=[o for o in f.by_type("IfcElement") if o.Name==(key if reference else name)]
        objects[key]=obj
    pump=objects["P-01"]
    if reference:
        items=pump.Representation.Representations[0].Items
        solids={k:(pump,m) for k,m in zip(NAMES,items,strict=True)}
    else:
        solids={m.SweptArea.ProfileName:(o,m) for o in pump.IsDecomposedBy[0].RelatedObjects
                for m in o.Representation.Representations[0].Items}
        if set(solids)!=set(NAMES):
            raise ValueError("Unexpected pump profiles")
    for key,obj in list(objects.items())[1:]:
        item,=obj.Representation.Representations[0].Items
        solids[key]=(obj,item)
    return objects,solids

def measure(pair):
    obj,m=pair
    T=placement(obj.ObjectPlacement)@get_axis2placement(m.Position)
    direction=T[:3,:3]@m.ExtrudedDirection.DirectionRatios
    center=T[:3,3]+direction*m.Depth/2
    p=m.SweptArea
    if p.Position and any(p.Position.Location.Coordinates):
        raise ValueError("Off-centre profile")
    if p.is_a("IfcRectangleProfileDef"):
        dims=dict(x=p.XDim,y=p.YDim,height=m.Depth)
    elif p.is_a("IfcCircleProfileDef"):
        dims=dict(length=m.Depth,diameter=2*p.Radius)
        if m.is_a("IfcExtrudedAreaSolidTapered"):
            near,far=2*p.Radius,2*m.EndSweptArea.Radius
            if direction[0]>0:
                near,far=far,near
            dims=dict(length=m.Depth,near_OD=near,far_OD=far)
    else:
        raise ValueError("Unexpected profile")
    return center,direction,dims

def graph(objects):
    owner={p.id():key for key,o in objects.items() for p in get_ports(o)}
    edges=set()
    for obj in objects.values():
        for p in get_ports(obj):
            for rel in (*p.ConnectedTo,*p.ConnectedFrom):
                a,b=rel.RelatingPort.id(),rel.RelatedPort.id()
                if a in owner and b in owner:
                    edges.add(tuple(sorted((owner[a],owner[b]))))
    return edges

def error_mm(a,b):
    return float(np.linalg.norm(np.subtract(a,b))*1000)

def compare():
    if hashlib.sha256(REF.read_bytes()).hexdigest()!="4f42294a5b8616f9538a03421b566201bdbd4266f7c614643aa6cfbe27ef6166":
        raise ValueError("Revalidate the v07 reference order before comparing")
    source,target=ifc.open(str(REF)),ifc.open(str(REC))
    ref,truth=extract(source,True)
    rec,pred=extract(target,False)
    rows=[]
    dims=[]
    for name in truth:
        a,u,x=measure(truth[name])
        b,v,y=measure(pred[name])
        if x.keys()!=y.keys():
            raise ValueError(name)
        for key in x:
            dims.append(dict(part=name,dimension=key,reference_mm=x[key]*1000,
                             reconstructed_mm=y[key]*1000,delta_mm=(y[key]-x[key])*1000))
        rows.append(dict(part=name,group="pump" if name in NAMES else "pipe",
                         center_mm=error_mm(a,b),axis_deg=float(np.degrees(np.arccos(np.clip(abs(u@v),0,1)))),
                         max_dimension_mm=max(abs(y[k]-x[k])*1000 for k in x),
                         **dict(zip(("dx_mm","dy_mm","dz_mm"),(b-a)*1000))))
    ports=[]
    for suffix,name in [("NegX","Side"),("PosZ","Upper")]:
        p,=[o for o in get_ports(ref["P-01"]) if o.Name=="P-01-"+suffix]
        q,=[o for o in get_ports(rec["P-01"]) if o.Name==name]
        ports.append(dict(name=name,reference_flow=p.FlowDirection,reconstructed_flow=q.FlowDirection,
                     error_mm=error_mm(placement(p.ObjectPlacement)[:3,3],placement(q.ObjectPlacement)[:3,3])))
    expected,actual=graph(ref),graph(rec)
    stats=dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (REF,REC)},
               ports=ports,matched=sorted(expected&actual),missing=sorted(expected-actual),extra=sorted(actual-expected))
    for group in ("pump","pipe","all"):
        subset=[r for r in rows if group=="all" or r["group"]==group]
        distances=np.array([r["center_mm"] for r in subset])
        errors=np.array([d["delta_mm"] for d in dims if d["part"] in {r["part"] for r in subset}])
        stats[group]=dict(count=len(subset),center_rmse_mm=float(np.sqrt(np.mean(distances**2))),
                          center_max_mm=float(distances.max()),dimensions=len(errors),
                          dimension_mae_mm=float(abs(errors).mean()),dimension_max_mm=float(abs(errors).max()))
    return rows,dims,stats

def save(rows,dims,stats):
    OUT.mkdir(parents=True,exist_ok=True)
    for name,data in [("components",rows),("dimensions",dims),("ports",stats["ports"])]:
        with (OUT/(name+".csv")).open("w",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
    (OUT/"metrics.json").write_text(json.dumps(stats,indent=2,allow_nan=False))
    from report import render
    (OUT/"index.html").write_text(render(rows,dims,stats),encoding="utf8")

if __name__=="__main__":
    save(*compare())


