# Component evidence mathematics

For each registered D455 capture let the aligned surface be a matrix \(Q_v\in\mathbb R^{N_v\times3}\) in metres and the corresponding RGB indices be \(U_v\in\mathbb Z^{N_v\times2}\) in pixels. The integrated capture routine checks time, frame and calibration. Concatenate A, B and C in order, then apply the existing two-housing split once. Mapping labels back by cumulative lengths requires identical point ordering in the material filter.

For each proposed component, summarize horizontal position and elevation in centimetres with robust limits for the prompt.

\[
 L_k=\operatorname{round}\big(100\,\operatorname{percentile}_{1,99}(Q_k[:,(x,z)])\big)
 \in\mathbb Z^{2\times2}.
\]

~~~python
bounds={k:np.rint(np.percentile(q[ids==i][:,[0,2]],[1,99],axis=0)*100).astype(int)
        for i,k in enumerate(PARTS,1)}
~~~

For 214855 the spindle occupies approximately x from −34 to −8 cm and z from 55 to 72 cm. The 1st and 99th percentiles reduce outlier influence. They do not reconstruct hidden extent. The 100-pixel cutoff excludes view A for this part. B and C retain 677 and 2161 distinct projected pixels under pooled segmentation.

Let \(S_{vk}=\{\lfloor q/0.03\rfloor:q\in Q_{vk}\}\) be occupied 3 cm cells. For each eligible view, both seeds must predict the proposed class with completed responses. A qualifying pair needs two such views, a camera baseline of at least 0.35 m, and a nonempty intersection.

\[
 b_{ij}=\|c_i-c_j\|_2,\qquad
 V_k=G_k\land\bigvee_{i<j}(M_{ik}\land M_{jk}\land[b_{ij}\ge0.35]\land[|S_{ik}\cap S_{jk}|>0]).
\]

~~~python
pairs=[[a,b] for a,b in combinations(good,2) if math.dist(cameras[a],cameras[b])>=.35 and common[a+"+"+b]>0]
~~~

The B–C baseline of 0.539 m passes the distance test. The additional Boolean G comes from the integrated pipeline's multi-phase geometry check. One common cell alone is insufficient. Neither paired seeds nor views are statistically independent. All six V values and the prior identity and decision safeguards must pass. See README for measured outcomes and validation plans.

## Combining two protocols

Evaluate the pair predicate separately for full scenes W and close-ups C. Do not mix single views across protocols. For the six unlabeled clusters, the lowest slab and highest projection anchor a layout check. The four remaining horizontal centers are ordered from inlet to motor. Additional width, height and overlap inequalities are in topology.py. The check is correlated with the original split.

\[
 Verified_k=G_k\land T_k\land(W_k\lor C_k).
\]

~~~python
return bool(geometry is True and topology and (wide or close))
~~~

For example, one valid pair in C and none in W passes when geometry and layout both agree. A separate agreement flag requires both protocols for every part. The fusion rule was developed after inspecting the initial failures. It is an exploratory coverage criterion, with no independent accuracy guarantee.
