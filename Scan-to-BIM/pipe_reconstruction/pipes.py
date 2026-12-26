"""Local coaxial envelope reconstruction for the resumed P-01 survey."""
import sys
sys.path.insert(0,"src/scan_bim/global_registration")
from register import (np, Path, json, zipfile, io, hashlib, DIGEST, OUT, DEST, world,
                      project, fusion, locate, ifc, geometry, root, spatial, pset, bounds, get_psets)
from ifcopenshell.api import system
from ifcopenshell.util.placement import get_local_placement

TARGET=OUT.parent/"pipe_reconstruction"

def cloud(a):
    _,aligned,_,_,_=locate(a)
    xyz=a["d455_points"].astype(float)
    uv=project(xyz,a["K"])
    r,g,b=a["d455_image"].reshape(480,640,3)[uv[:,1],uv[:,0]].T.astype(float)
    mask=(g>.51*r)&(r>1.3*g)&(g>1.15*b)&(b>.22*g)&(xyz[:,0]<3.6)
    p=world(xyz,a["d455_points_pose"])
    check,R,t=fusion.align(p[mask])
    np.testing.assert_allclose(check,aligned)
    return p@R.T-t

def fit(rim,clouds):
    k=rim["axis"]
    u=np.eye(3)[k]*(1 if k==2 else -1)
    face=rim["center"]+u*rim["length"]/2
    p=np.vstack(clouds)-face
    v=np.repeat(np.arange(3),list(map(len,clouds)))
    a=p@u
    r=np.linalg.norm(np.delete(p,k,1),axis=1)
    keep=(a>0)&(a<(1.1 if k==0 else .38))&(r<rim["radius"]+.025)
    a,r,v=a[keep],r[keep],v[keep]
    bins=np.floor(a/.01).astype(int)
    profile=np.array([[(i+.5)*.01,np.median(r[bins==i])] for i in np.unique(bins)
                      if sum(bins==i)>=20])
    if len(profile)<12:
        raise ValueError("Insufficient profile")
    s,y=profile.T
    if np.max(np.diff(s[s<(.85 if k==0 else .27)]))>.055:
        raise ValueError("Discontinuous profile")
    flange=(s<.115)&(abs(y-rim["radius"])<.012)
    if flange.sum()<4:
        raise ValueError("No matching flange")
    end=round(float(s[flange].max()+.005),4)
    parts=[]
    def add(kind,start,stop,r0,r1):
        m=(a>=start)&(a<stop)
        if stop<=start or min(r0,r1)<=0 or m.sum()<100:
            raise ValueError("Unsupported interval")
        expected=r0+(r1-r0)*(a[m]-start)/(stop-start)
        residual=abs(r[m]-expected)
        if np.median(residual)>.006:
            raise ValueError("Poor surface fit")
        parts.append(dict(kind=kind,start_m=start,end_m=stop,radii_m=[float(r0),float(r1)],
                          views_ABC=np.bincount(v[m],minlength=3).tolist(),
                          median_mm=float(np.median(residual)*1000),p95_mm=float(np.percentile(residual,95)*1000),
                          leading_gap_m=float(max(0,a[m].min()-start))))
    radius=np.median(y[flange])
    add("FLANGE",0.,end,radius,radius)
    if k==0:
        region=(s>end+.01)&(s<.75)
        def candidate(b):
            x=np.minimum(s[region],b)-end
            slope,start=np.polyfit(x,y[region],1)
            return np.mean((y[region]-start-slope*x)**2),b,start,slope
        _,b,start,slope=min(candidate(float(b)) for b in np.arange(.25,.65,.005))
        if not .02<slope<.2:
            raise ValueError("Unconfirmed transition")
        radius=start+slope*(b-end)
        add("TRANSITION",end,b,start,radius)
        end=b
    else:
        radius=np.median(y[(s>end+.02)&(s<.23)])
    bad=s[(s>end)&(abs(y-radius)>.003)]
    if not len(bad) or not np.isfinite(radius):
        raise ValueError("No segment boundary")
    add("RIGIDSEGMENT",end,round(float(bad[0]-.005),4),radius,radius)
    return dict(face=face.tolist(),axis=u.tolist(),parts=parts,profile=profile.tolist())

def frame(origin,u):
    M=np.eye(4)
    M[:3,0]=[0,1,0]
    M[:3,1]=np.cross(u,M[:3,0])
    M[:3,2]=u
    M[:3,3]=origin
    return M

def write(branches,T,path):
    f=ifc.open(str(DEST/"Hall_P01.ifc"))
    pump,=f.by_type("IfcPump")
    np.testing.assert_allclose(get_local_placement(pump.ObjectPlacement),T,atol=1e-7)
    if get_psets(pump)["InspectionEvidence"]["SourceSHA256"]!=DIGEST:
        raise ValueError("Archive mismatch")
    storey,=f.by_type("IfcBuildingStorey")
    body=next(x for x in f.by_type("IfcGeometricRepresentationSubContext") if x.ContextIdentifier=="Body")
    def port(element,name,P,d):
        obj=system.add_port(f,element=element)
        obj.Name=name
        obj.PredefinedType="PIPE"
        obj.FlowDirection="NOTDEFINED"
        geometry.edit_object_placement(f,product=obj,matrix=frame(P,d))
        return obj
    for name,row in branches.items():
        P=T[:3,:3]@row["face"]+T[:3,3]
        d=T[:3,:3]@row["axis"]
        last=port(pump,name,P,d)
        for part in row["parts"]:
            kind=part["kind"]
            label=name+" "+kind
            cls="IfcPipeSegment" if kind=="RIGIDSEGMENT" else "IfcPipeFitting"
            obj=root.create_entity(f,ifc_class=cls,predefined_type=kind,name=label)
            spatial.assign_container(f,products=[obj],relating_structure=storey)
            start,stop=part["start_m"],part["end_m"]
            geometry.edit_object_placement(f,product=obj,matrix=frame(P+d*start,d))
            r0,r1=part["radii_m"]
            profile=f.createIfcCircleProfileDef("AREA",None,None,r0)
            args=[profile,f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0.,0.,0.))),
                  f.createIfcDirection((0.,0.,1.)),stop-start]
            if r0==r1:
                solid=f.createIfcExtrudedAreaSolid(*args)
            else:
                solid=f.createIfcExtrudedAreaSolidTapered(*args,f.createIfcCircleProfileDef("AREA",None,None,r1))
            rep=f.createIfcShapeRepresentation(body,"Body","SweptSolid" if r0==r1 else "AdvancedSweptSolid",[solid])
            geometry.assign_representation(f,product=obj,representation=rep)
            ps=pset.add_pset(f,product=obj,name="ScanEvidence")
            pset.edit_pset(f,pset=ps,properties=dict(Source=DIGEST,StartODmm=r0*2000,EndODmm=r1*2000,
                LeadingGapmm=part["leading_gap_m"]*1000,MedianResidualmm=part["median_mm"],
                SamplesABC=str(part["views_ABC"]),EnvelopeOnly=True,RoleHypothesis=name))
            incoming=port(obj,label+" start",P+d*start,-d)
            system.connect_port(f,port1=last,port2=incoming)
            last=port(obj,label+" end",P+d*stop,d)
        last.Name=name+" survey limit"
    f.write(str(path))

def verify(path):
    f=ifc.open(str(path))
    logger=ifc.validate.json_logger()
    ifc.validate.validate(f,logger)
    if logger.statements:
        raise ValueError(logger.statements[:1])
    links=f.by_type("IfcRelConnectsPorts")
    for link in links:
        a,b=[get_local_placement(p.ObjectPlacement) for p in (link.RelatingPort,link.RelatedPort)]
        np.testing.assert_allclose(a[:3,3],b[:3,3],atol=1e-7,rtol=0)
        np.testing.assert_allclose(a[:3,2],-b[:3,2],atol=1e-7)
    elements=f.by_type("IfcPipeSegment")+f.by_type("IfcPipeFitting")
    pairs={frozenset([l.RelatingPort.id(),l.RelatedPort.id()]) for l in links}
    if len(pairs)!=5 or len(set().union(*pairs))!=10 or len(elements)!=5 or len(f.by_type("IfcDistributionPort"))!=12:
        raise ValueError("Topology mismatch")
    for obj in elements:
        if not np.all(np.diff(bounds(obj),axis=0)>0):
            raise ValueError("Invalid solid")

def run(source):
    raw=Path(source).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("Unexpected archive")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        clouds=[cloud(np.load(io.BytesIO(z.read("scan_"+v+".npz")),allow_pickle=False)) for v in "ABC"]
    objects=json.loads((OUT/"parameters.json").read_text())["objects"]
    T=np.array(json.loads((DEST/"transform.json").read_text())["local_to_hall_m"])
    branches={name:fit(next(o for o in objects if o["name"]==key),clouds)
              for name,key in [("Side","side_rim"),("Upper","upper_rim")]}
    TARGET.mkdir(parents=True,exist_ok=True)
    path=TARGET/"P01_pipes.ifc"
    write(branches,T,path)
    verify(path)
    (TARGET/"profiles.json").write_text(json.dumps(branches,indent=2,allow_nan=False))
    from preview import draw
    draw(branches,T,TARGET)
    for name,row in branches.items():
        print(name,row["parts"])

if __name__=="__main__":
    run(sys.argv[1])


