# Evidence requirements

For two 3D camera positions and pedestal estimates in the same odometry frame, distances in metres must satisfy $\|c_i-c_j\|_2\ge0.35$ and $\|b_i-b_j\|_2\le0.30$. A 0.50 m baseline and 0.10 m disagreement satisfy these inequalities. Both views must have different image hashes and read P-01.

~~~python
baseline = math.dist(a["camera"], b["camera"])
disagreement = math.dist(a["pedestal"], b["pedestal"])
~~~

Three frames give $3(3-1)/2=3$ possible pairs. Only B and C pass. Let $v_k,g_k$ indicate the joint visibility decision and archived geometry support for group k. The six-dimensional Boolean vectors must satisfy $\prod_{k=1}^6 v_k g_k=1$. A single missing group reduces the product to zero. Completion also requires three distinct images, identity agreement and model approval.

~~~python
distinct = len({r["sha"] for r in rows})==len(rows)==3
~~~

Observed check agreement is $23/23$. These dependent cases exercise decision logic. No population accuracy is inferred. See README.md for inputs and limitations.
