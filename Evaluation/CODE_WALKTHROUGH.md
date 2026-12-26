# Geometry, ablation and reliability

[Project](../README.md) · [Evidence](dimensions.csv) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Compare reconstructed solids with the pinned reference only after fitting. Centre RMSE fell from 8.49 to 3.11 mm across 16 solids. Each of the four ablation variants matched 2 of 4 cases, so the small set shows no gain. Reliability accepted 12 of 17 trials. The 40 reused combinations yielded 8 TAG_MATCH, 12 OTHER_ASSET, 16 REINSPECT and 4 HUMAN_REVIEW outcomes. These combinations share observations. Collect a held-out test set next.

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## compare

The project defines the procedure below. It uses IfcOpenShell and Python for supporting operations.

~~~python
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
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Geometry, ablation and reliability | [Source](bim_accuracy/evaluate.py#L74-L110) | bim_accuracy/evaluate.py | compare | 74–110 | IfcOpenShell and Python |

