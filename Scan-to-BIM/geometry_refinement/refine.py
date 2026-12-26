"""Refine only observed support edges and the tangent to the side elbow."""
import sys, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
import ifcopenshell as ifc
from ifcopenshell.util.system import get_ports
from ifcopenshell.util.placement import get_local_placement
from ifcopenshell.api import geometry, pset
sys.path.insert(0,"src/scan_bim/pipe_reconstruction")
from pipes import cloud, verify, OUT, TARGET, DIGEST, bounds, get_psets
from preview import draw

DEST=OUT.parent/"geometry_refinement"

def height(q,obj):
    x,y,z=obj["center"]
    w,d,h=obj["size"]
    X,Y,Z=q.T
    low=z-h/2
    mask=(abs(X-x)<.45*w)&(abs(Y-y+d/2)<.012)
    values=np.sort(Z[mask&(Z>low+.005)&(Z<low+h+.015)]-low)
    if len(values)<150 or values[0]>.02:
        raise ValueError("Missing front face")
    gaps=np.flatnonzero(np.diff(values)>.008)
    if not len(gaps) or gaps[0]<100 or len(values)-gaps[0]<20:
        raise ValueError("No supported edge")
    return float(np.median(values[gaps[0]-4:gaps[0]+1]))

def tangent(s,y):
    # Fit a flat outer contour followed by a tangent circular arc.
    if len(s)<25 or np.ptp(s)<.25:
        raise ValueError("Insufficient longitudinal span")
    level=np.median(y[:len(y)//4])
    rise=y-level
    if rise[-1]<.02:
        raise ValueError("No bend")
    candidates=[]
    for b in np.arange(s[5],s[-10],.001):
        x=np.maximum(s-b,0)
        curved=rise>.01
        radius=np.median((x[curved]**2+rise[curved]**2)/(2*rise[curved]))
        if radius<=x.max():
            continue
        error=rise-(radius-np.sqrt(radius**2-x**2))
        candidates.append((float(np.mean(error**2)**.5),float(b),float(radius)))
    if not candidates or min(candidates)[0]>.003:
        raise ValueError("Unsupported arc")
    return min(candidates)

def refine(clouds,objects,side):
    result={}
    for name in ("drive_saddle","casing_foot"):
        o=objects[name]
        estimates=[height(q,o) for q in clouds]
        if np.ptp(estimates)>.005:
            raise ValueError("Inconsistent heights")
        new=float(np.median(estimates))
        o["center"][2]+=(new-o["size"][2])/2
        o["size"][2]=new
        result[name]=estimates
    tail=side["parts"][-1]
    start=tail["start_m"]
    radius=tail["radii_m"][0]
    q=np.vstack(clouds)-side["face"]
    a,y,z=-q[:,0],q[:,1],q[:,2]
    region=(a>start)&(a<tail["end_m"]+2*radius)&(abs(z)<.15*radius)&(y<0)&(y>-1.2*radius)
    bins=np.floor(a[region]/.01)
    pairs=[(np.median(a[region][bins==i]),np.median(y[region][bins==i])) for i in np.unique(bins) if sum(bins==i)>=10]
    s,v=np.asarray(pairs).T
    if np.max(np.diff(s))>.025:
        raise ValueError("Broken contour")
    rmse,b,r=tangent(s,v)
    if b<=start or b>=tail["end_m"]:
        raise ValueError("Outside original run")
    result.update(tangent_m=b,outer_radius_m=r,contour_rmse_mm=rmse*1000)
    radial=np.hypot(y,z)
    use=(a>=start)&(a<b)&(radial<objects["side_rim"]["radius"]+.025)
    views=np.repeat(np.arange(3),list(map(len,clouds)))
    med,p95=np.percentile(abs(radial[use]-radius)*1000,[50,95])
    tail.update(end_m=b,views_ABC=np.bincount(views[use],minlength=3).tolist(),median_mm=med,p95_mm=p95)
    return result

def write(objects,tail,path):
    f=ifc.open(str(TARGET/"P01_pipes.ifc"))
    pump,=f.by_type("IfcPump")
    if get_psets(pump)["InspectionEvidence"]["SourceSHA256"]!=DIGEST:
        raise ValueError("Wrong baseline")
    updated=set()
    for part in pump.IsDecomposedBy[0].RelatedObjects:
        for solid in part.Representation.Representations[0].Items:
            key=solid.SweptArea.ProfileName
            if key in ("drive_saddle","casing_foot"):
                solid.Depth=objects[key]["size"][2]
                updated.add(key)
                ps=f.by_id(get_psets(part)["InspectionEvidence"]["id"])
                pset.edit_pset(f,pset=ps,properties={"P95mm":None,"SupportFit":"Three-view front edge"})
    if len(updated)!=2:
        raise ValueError("Missing supports")
    pipe,=[o for o in f.by_type("IfcPipeSegment") if o.Name=="Side RIGIDSEGMENT"]
    length=tail["end_m"]-tail["start_m"]
    pipe.Representation.Representations[0].Items[0].Depth=length
    port,=[p for p in get_ports(pipe) if p.Name=="Side survey limit"]
    M=get_local_placement(pipe.ObjectPlacement)
    M[:3,3]+=M[:3,2]*length
    geometry.edit_object_placement(f,product=port,matrix=M)
    ps=f.by_id(get_psets(pipe)["ScanEvidence"]["id"])
    pset.edit_pset(f,pset=ps,properties=dict(SamplesABC=str(tail["views_ABC"]),MedianResidualmm=float(tail["median_mm"])))
    f.write(str(path))
    verify(path)
    check=ifc.open(str(path))
    end,=[p for p in check.by_type("IfcDistributionPort") if p.Name=="Side survey limit"]
    np.testing.assert_allclose(get_local_placement(end.ObjectPlacement),M,atol=1e-7,rtol=0)
    for part in check.by_type("IfcBuildingElementProxy"):
        bounds(part)

def run(source):
    raw=Path(source).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("Unexpected capture")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        clouds=[cloud(np.load(io.BytesIO(z.read("scan_"+v+".npz")),allow_pickle=False)) for v in "ABC"]
    objects={o["name"]:o for o in json.loads((OUT/"parameters.json").read_text())["objects"]}
    branches=json.loads((TARGET/"profiles.json").read_text())
    result=refine(clouds,objects,branches["Side"])
    DEST.mkdir(parents=True,exist_ok=True)
    write(objects,branches["Side"]["parts"][-1],DEST/"P01_refined.ifc")
    T=np.array(json.loads((OUT.parent/"global_registration/transform.json").read_text())["local_to_hall_m"])
    draw(branches,T,DEST)
    (DEST/"fit.json").write_text(json.dumps(dict(diagnostics=result,objects=objects,branches=branches),indent=2,allow_nan=False))
    print(result)

if __name__=="__main__":
    run(sys.argv[1])
