# Pump reconstruction and registration

[Project](../README.md) · [Evidence](P01.ifc) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Follow [fitting](scan_to_bim/), [registration](global_registration/), [connections](pipe_reconstruction/) and [refinement](geometry_refinement/). Registered RGB-D points support a model with six component proxies, three fittings and two pipe segments. Wall controls anchor the assembly. Survey independent controls before reporting absolute accuracy.

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## world

The project defines the procedure below. It uses NumPy and IfcOpenShell for supporting operations.

~~~python
def world(p,pose):
    x,y,z,w=pose[3:]
    s=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return p@(np.eye(3)+2*w*s+2*s@s).T+pose[:3]
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Pump reconstruction and registration | [Source](global_registration/register.py#L18-L21) | global_registration/register.py | world | 18–21 | NumPy and IfcOpenShell |

