import io,json,zipfile,sys
from pathlib import Path
import numpy as np
from review import project

def load(z,i):
    a=np.load(io.BytesIO(z.read('bypass_20261221_015443/scan_'+i+'.npz')))
    if (str(a["d455_image_encoding"])!="rgb8" or a["d455_points_stamp_ns"]!=a["d455_image_stamp_ns"]
        or a["d455_points_frame"]!=a["d455_image_frame"] or np.any(a["D"])):
        raise ValueError("Camera association failed")
    xyz=a['d455_points'].astype(float)
    uv=project(xyz,a['K'])
    rgb=a['d455_image'].reshape(480,640,3)[uv[:,1],uv[:,0]]
    r,g,b=rgb.T.astype(float)
    pose=a['d455_points_pose']
    x,y,z0,w=pose[3:]
    S=np.array([[0,-z0,y],[z0,0,-x],[-y,x,0]])
    world=xyz@(np.eye(3)+2*w*S+2*S@S).T+pose[:3]
    mask=(g>.51*r)&(r>1.3*g)&(g>1.15*b)&(b>.22*g)&(xyz[:,0]<3.6)
    return world[mask],uv[mask],rgb[mask],pose


def align(p):
    # Front vertical face and top plane of the common pedestal.
    low=p[p[:,2]<.42]
    bins=np.arange(.12,.43,.005)
    peak=bins[np.histogram(low[:,2],bins)[0].argmax()]+.0025
    top=np.median(low[abs(low[:,2]-peak)<.006,2])
    slab=low[low[:,2]<top-.02]
    edge=slab[slab[:,1]>np.percentile(slab[:,1],90)-.10]
    for _ in range(3):
        m,b=np.polyfit(edge[:,0],edge[:,1],1)
        edge=edge[abs(edge[:,1]-m*edge[:,0]-b)<.012]
    R=np.array([[-1,-m,0],[m,-1,0],[0,0,1.]])
    R[:2]/=np.sqrt(1+m*m)
    front=np.median(edge@R[1])
    bounds=np.percentile(low@R[0],[.05,99.95])
    if len(edge)<500 or not 2.45<np.ptp(bounds)<2.75:
        raise ValueError("Unreliable base alignment")
    offset=np.array([bounds.mean(),front,top])
    return p@R.T-offset,R,offset


OUT=Path("outputs/vlm/mission01/fusion")
SOURCE=OUT.parent/"qwen3_vl/detections.json"
NAMES=["unknown","base","pump_casing","drive_housing","shaft_or_coupling","side_connector","upper_connector"]
COLORS=[[139,149,164],[100,143,224],[31,214,178],[255,166,63],[245,102,151],[166,123,246],[242,224,94]]

def split(q):
    x,y,z=q.T
    bins=np.arange(-1.35,1.4,.02)
    occupied=np.histogram(x[abs(z-.39)<.04],bins)[0]>10
    edges=bins[np.flatnonzero(np.diff(np.r_[False,occupied,False]))]
    if len(edges)!=4:
        raise ValueError("Expected two separated housings")
    left,a,b,right=edges
    mid=(left+a)/2
    wide=(abs(abs(x-mid)-.25)<.02)&(abs(y-.5)<.055)
    cap=np.percentile(z[wide],99.9)
    ids=np.select([z<.006,x<left,x<a,x<b-.01,x<=right],[1,5,2,4,3],0)
    ids[(ids==2)&(z>cap+.003)]=6
    return ids,edges,cap

def vote(parts,uv,ids):
    # Score the fraction of a geometric component covered by each compatible box.
    words=["","base","pump","motor","shaft","pipe","valve"]
    score=np.zeros(7)
    for p in parts:
        name=p["name"].lower()
        x,y,X,Y=np.array(p["bbox_2d"])*[.64,.48,.64,.48]
        inside=(uv[:,0]>=x)&(uv[:,0]<X)&(uv[:,1]>=y)&(uv[:,1]<Y)
        for k in range(1,7):
            if words[k] in name and not (k==2 and "base" in name):
                mask=ids==k
                if mask.any():
                    score[k]=max(score[k],inside[mask].mean())
    return score

def pool(points,view,labels):
    keys=np.floor(points/.01).astype(int)
    _,inv=np.unique(keys,axis=0,return_inverse=True)
    inv=inv.ravel()
    seen=np.zeros((len(np.bincount(inv)),3),bool)
    seen[inv,view]=True
    # Each camera contributes one centroid and one class vote per occupied cell.
    pair=inv*3+view
    counts=np.bincount(pair,minlength=seen.size)
    xyz=np.column_stack([np.bincount(pair,weights=c,minlength=seen.size)/counts.clip(1) for c in points.T])
    xyz=xyz.reshape(-1,3,3).sum(1)/seen.sum(1)[:,None]
    hist=np.bincount(pair*7+labels,minlength=seen.size*7).reshape(-1,3,7)
    winners=np.eye(7)[hist.argmax(2)]*seen[:,:,None]
    votes=winners.sum(1)
    result=votes.argmax(1)
    result[2*votes.max(1)<=seen.sum(1)]=0
    return xyz,result,seen

def overlap(arrays):
    cells=[set(map(tuple,np.floor(p/.03).astype(int))) for p in arrays]
    return [round(len(a&b)/len(a|b),4) for a,b in [(cells[0],cells[1]),(cells[0],cells[2]),(cells[1],cells[2])]]

def write_cloud(name,xyz,ids,n):
    header=f"""ply
format ascii 1.0
element vertex {len(ids)}
property float x
property float y
property float z
property uchar red
property uchar green
property uchar blue
property uchar label
property uchar views
end_header"""
    np.savetxt(OUT/(name+".ply"),np.c_[xyz,np.array(COLORS)[ids],ids,n],
               fmt="%.5f %.5f %.5f %d %d %d %d %d",header=header,comments="")

def run(source):
    OUT.mkdir(exist_ok=True,parents=True)
    pred=json.loads(SOURCE.read_text())["views"]
    clouds=[]; transforms=[]; pixels=[]; scores=[]
    with zipfile.ZipFile(source) as archive:
        for i in "ABC":
            p,u,_,pose=load(archive,i)
            q,R,t=align(p)
            clouds.append(q)
            transforms.append(dict(view=i,R=R.tolist(),offset=t.tolist(),pose=pose.tolist()))
            pixels.append(u)
    points=np.vstack(clouds)
    views=np.repeat(np.arange(3),list(map(len,clouds)))
    labels,edges,cap=split(points)
    for j,i in enumerate("ABC"):
        scores.append(vote(pred[i]["parts"],pixels[j],labels[views==j]))
    scores=np.array(scores)
    supported=scores.max(0)>=.50
    labels[~supported[labels]]=0
    xyz,ids,seen=pool(points,views,labels)
    n=seen.sum(1)
    write_cloud("assembly",xyz,ids,n)
    multi=n>=2
    write_cloud("multi_only",xyz[multi],ids[multi],n[multi])
    parts=[]
    for k,name in enumerate(NAMES):
        m=ids==k
        if not m.any(): continue
        write_cloud(name,xyz[m],ids[m],n[m])
        parts.append(dict(id=k,name=name,color=COLORS[k],cells=int(m.sum()),multi=int(multi[m].sum()),
            box_coverage_ABC=scores[:,k].round(3).tolist(),span_m=np.ptp(xyz[m],axis=0).round(3).tolist()))
    # Keep C fixed for both measurements to avoid shifting the comparison grid.
    reference=np.array(transforms[2]["R"])
    origin=np.array(transforms[2]["offset"])
    subsets=[q[q[:,2]>.025] for q in clouds]
    prior=[(q+a["offset"])@np.array(a["R"])@reference.T-origin for q,a in zip(subsets,transforms)]
    result=dict(frame="pedestal front edge midpoint, X right Y away Z up, metres",voxel_m=.01,
        before_AB_AC_BC=overlap(prior),after_AB_AC_BC=overlap(subsets),edges=edges.tolist(),cap=float(cap),
        transforms=transforms,parts=parts,total=len(ids),multi=int(multi.sum()))
    (OUT/"fusion.json").write_text(json.dumps(result,indent=2))
    from viewer import render
    render(OUT,xyz,ids,n,result)
    print(result["before_AB_AC_BC"],result["after_AB_AC_BC"],len(ids),multi.sum(),cap)
    print(scores)
    for a in parts: print(a["name"],a["cells"],a["multi"],a["span_m"])

if __name__=="__main__":
    run(sys.argv[1])

