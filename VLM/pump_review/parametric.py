"""Parametric approximation of a level, X-aligned simulated pump assembly."""
from pathlib import Path
import json
import numpy as np

ROOT=Path("outputs/vlm/mission01")
OUT=ROOT/"parametric"

def circle(q):
    """Robust partial arc fit, in metres."""
    if len(q)<30 or not np.isfinite(q).all():
        raise ValueError("Insufficient usable arc")
    A=np.c_[2*q,np.ones(len(q))]
    rhs=(q*q).sum(1)
    keep=np.ones(len(q),bool)
    for _ in range(7):
        beta,_,rank,_=np.linalg.lstsq(A[keep],rhs[keep],rcond=None)
        if rank<3:
            raise ValueError("Degenerate arc")
        center=beta[:2]
        r=np.sqrt(beta[2]+center@center)
        err=abs(np.linalg.norm(q-center,axis=1)-r)
        keep=err<=max(.003,2.5*np.median(err))
    return center,r

def bounds(q):
    return np.percentile(q,[.2,99.8],axis=0)

def fit(groups):
    objects=[]
    def box(name,k,p,z0,z1):
        lo,hi=bounds(p[:,:2])
        low,high=np.r_[lo,z0],np.r_[hi,z1]
        objects.append(dict(name=name,label=k,shape="box",center=((low+high)/2).tolist(),size=(high-low).tolist()))
    def tube(name,k,axis,lo,hi,arc):
        c,r=circle(np.delete(arc,axis,axis=1))
        objects.append(dict(name=name,label=k,shape="cylinder",axis=axis,
            center=np.insert(c,axis,(lo+hi)/2).tolist(),radius=float(r),length=float(hi-lo)))
        return c,r
    base,pump,motor,shaft,side,top=groups
    box("base",1,base,bounds(base[:,2])[0],0.)
    ends=[]
    for k,p,name in [(2,pump,"pump_casing"),(3,motor,"drive_housing")]:
        x,y,z=p.T
        lo,hi=bounds(x)
        band=(x>lo+.04)&(x<hi-.04)&(z>(.29 if k==2 else .44))&(z<1.01)
        c,r=tube(name,k,0,lo,hi,p[band])
        # Infer end planes from interior disk samples when observed.
        radial=np.hypot(y-c[0],z-c[1])
        disk=(radial<.91*r)&(z>.41)
        for end in (-1,1):
            values=x[disk&(abs(x-(lo if end<0 else hi))<.035)]
            if len(values)>80:
                if end<0:
                    lo=np.median(values)
                else:
                    hi=np.median(values)
        objects[-1]["center"][0]=float((lo+hi)/2)
        objects[-1]["length"]=float(hi-lo)
        ends.append((lo,hi,c,r))
    for k,p in [(2,pump),(3,motor)]:
        c,r=ends[k-2][2:]
        low=p[p[:,2]<.17]
        if k==3:
            step=np.percentile(p[p[:,1]<.28,2][p[p[:,1]<.28,2]<.31],99.9)
            box("drive_foot",3,low,0.,step)
            low=p[(p[:,2]>step+.009)&(p[:,2]<.328)]
        half=np.ptp(bounds(low[:,1]))/2
        contact=c[1]-np.sqrt(r*r-half*half)
        box("casing_foot" if k==2 else "drive_saddle",k,low,0. if k==2 else step,contact)
    tube("shaft_candidate",4,0,ends[0][1],ends[1][0],shaft)
    for k,q,axis,name in [(5,side,0,"side"),(6,top,2,"upper")]:
        t=q[:,axis]
        lo,hi=bounds(t)
        middle=(t>lo+.32*(hi-lo))&(t<lo+.55*(hi-lo))
        if k==5:
            hi=ends[0][0]
        else:
            lo=ends[0][2][1]+ends[0][3]-.015
        c,r=circle(np.delete(q[middle],axis,axis=1))
        radial=np.linalg.norm(np.delete(q,axis,axis=1)-c,axis=1)
        rim=radial>r+.025
        edge=bounds(t[rim])[1 if k==5 else 0]
        a,b=(edge,hi) if k==5 else (lo,edge)
        tube(name+"_neck",k,axis,a,b,q[(t>a+.006)&(t<b-.006)])
        a,b=(lo,edge) if k==5 else (edge,hi)
        tube(name+"_rim",k,axis,a,b,q[rim&(t>a+.006)&(t<b-.006)])
    return objects

def distance(p,obj):
    q=p-obj["center"]
    if obj["shape"]=="box":
        d=abs(q)-np.array(obj["size"])/2
    else:
        a=obj["axis"]
        d=np.c_[np.linalg.norm(np.delete(q,a,axis=1),axis=1)-obj["radius"],abs(q[:,a])-obj["length"]/2]
    return np.abs(np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(d.max(1),0))

def evaluate(test,objects):
    report={}
    errors=[]
    for k,q in enumerate(test,1):
        err=np.min([distance(q,o) for o in objects if o["label"]==k],axis=0)*1000
        errors.append(err)
    for k,e in enumerate(errors+[np.concatenate(errors)]):
        report[str(k+1) if k<6 else "all"]=dict(count=len(e),median_mm=float(np.median(e)),
            p95_mm=float(np.percentile(e,95)),rmse_mm=float(np.sqrt(np.mean(e**2))),within10mm=float(np.mean(e<=10)))
    return report

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    cloud=np.loadtxt(ROOT/"fusion/assembly.ply",skiprows=12)
    train,test=[],[]
    rng=np.random.default_rng(42)
    for k in range(1,7):
        q=rng.permutation(cloud[cloud[:,6]==k,:3])
        test.append(q[:len(q)//5])
        train.append(q[len(q)//5:])
    objects=fit(train)
    metrics=evaluate(test,objects)
    model=dict(units="m",frame="fusion base front midpoint, Z up",axes=["X","Y","Z"],
        excluded_unknown=int(sum(cloud[:,6]==0)),objects=objects,validation=metrics)
    (OUT/"parameters.json").write_text(json.dumps(model,indent=2,allow_nan=False))
    from solids import export
    export(OUT/"parameters.json",cloud)
    print(metrics["all"])
    return model,cloud

if __name__=="__main__":
    run()

