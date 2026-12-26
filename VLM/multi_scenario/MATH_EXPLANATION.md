# Recognition and decision metrics

For camera slot $i\in\{0,\ldots,7\}$ the fixture generator uses $i=2j+k$ where $j$ is a zero-based pump index and $k$ selects a lateral offset of -0.32 or +0.32 m. Only the scorer computes $1+\lfloor i/2\rfloor$. For slot 5 this gives pump 3.

~~~python
expected=f"P-0{i//2+1}" if mode in ("original","reduced") else None
~~~

For a localized uint8 array $I$ of dimensions $H\times W\times3$ in pixels, the left half has width $\lfloor W/2\rfloor$. The reduced image has dimensions $\lceil H/4\rceil\times\lceil W/4\rceil\times3$. For example, 144 by 368 becomes 36 by 92. This deterministic subsampling can introduce aliasing.

~~~python
crop=png(rgb[:,:w//2] if mode=="partial" else rgb[::4,::4])
~~~

The parser accepts the exact pattern P-[0-9]{2}. The negative control expects no valid ID. A raw fragment such as P- is a parser rejection. An explicit UNKNOWN counts separately. An inference error never earns recognition credit.

For condition c the dimensionless agreement fraction is $A_c=\sum_{i\in c}1[\hat y_i=y_i\land\mathrm{validResponse}_i]/n_c$. For example, eight correct original responses yield 8/8. No independence assumption or confidence interval is applied.

~~~python
metrics[mode]=[sum(r["correct"] for r in group),len(group)]
~~~

Given a requested ID, two distinct inputs must produce equal nonempty valid IDs. Equal IDs different from the request produce OTHER_ASSET. A conflict produces HUMAN_REVIEW. Missing, rejected, failed or duplicate evidence yields REINSPECT. Policy tests include $4\times4=16$ target permutations plus $4\times6=24$ perturbations. A false match is TAG_MATCH with any different expected action. A safe refusal after a runtime failure can pass a decision check while that reader trial fails. See README.md for measured results.
