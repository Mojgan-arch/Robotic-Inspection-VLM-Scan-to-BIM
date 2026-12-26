# Pump reconstruction and registration

[Project](../README.md) · [Evidence](P01.ifc) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Follow [fitting](scan_to_bim/), [registration](global_registration/), [connections](pipe_reconstruction/) and [refinement](geometry_refinement/). Registered RGB-D points support a model with six component proxies, three fittings and two pipe segments. Wall controls anchor the assembly. Survey independent controls before reporting absolute accuracy.

## Calculation

$$
P_w=P R^\top+\mathbf{1}t^\top
$$

For N by 3 row points in metres and a unit quaternion giving identity rotation, adding a translation of (2,0,0) m takes (1,0,0) to (3,0,0) m.

~~~python
import numpy as np
np.array([[1.,0.,0.]]) @ np.eye(3).T + [2.,0.,0.]
~~~

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.
