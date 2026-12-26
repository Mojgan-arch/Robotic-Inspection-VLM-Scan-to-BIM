# Visual decisions and component evidence

[Project](../README.md) · [Evidence](inspection.json) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Read [identity checks](robust_identity/) before [component grounding](component_grounding/). View A was inconclusive. B and C confirmed P-01. Fusion gives each camera one vote per occupied cell, reducing bias from dense captures. Live inference needs Ollama and Qwen3-VL. Test stronger occlusion and independent assets next.

## Calculation

$$
k=\lfloor p/(0.01\,\mathrm{m})\rfloor
$$

Each row of the N by 3 point matrix is in metres. A coordinate of 0.025 m maps to cell 2. Negative coordinates round down.

~~~python
import math
math.floor(.025 / .01)
~~~

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.
