# Visual decisions and component evidence

[Project](../README.md) · [Evidence](inspection.json) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Read [identity checks](robust_identity/) before [component grounding](component_grounding/). View A was inconclusive. B and C confirmed P-01. Fusion gives each camera one vote per occupied cell, reducing bias from dense captures. Live inference needs Ollama and Qwen3-VL. Test stronger occlusion and independent assets next.

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## pool

The project defines the procedure below. It uses NumPy for supporting operations.

~~~python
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
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Visual decisions and component evidence | [Source](pump_review/fusion.py#L79-L95) | pump_review/fusion.py | pool | 79–95 | NumPy |

