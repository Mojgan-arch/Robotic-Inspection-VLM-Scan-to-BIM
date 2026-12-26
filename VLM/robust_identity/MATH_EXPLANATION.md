# Evidence mathematics

For each segmented binary glyph of height h and width w pixels, resize the 7 by 5 binary template to its occupied rectangle. The mismatch fraction is dimensionless.

\[
 e_c=\frac{1}{hw}\sum_{i,j}[G_{ij}\ne T^c_{ij}].
\]

Require the smallest error at most 0.19 and runner-up margin at least 0.035. For example, 3 and 7 unequal pixels out of 100 yield 0.03 and 0.07, passing both tests. This assumes separate dark glyphs on the simulator plate.

~~~python
errors[c]=round(float(np.mean(glyph!=template)),5)
valid=all(a[1]<=.19 and b[1]-a[1]>=.035 for a,b in best)
~~~

For each transformation t require at least two of three exact canonical readings to match the verified glyph string g, with no competing valid ID. The original and contrast votes share the same camera.

\[
 V_t=\sum_{s\in\{13,61,107\}}[C(r_{ts})=g],\qquad \min_t V_t\ge2.
\]

A valid glyph is required. Only letter case is normalized. A count of 3 and 1 fails. The seeds measure sensitivity and do not supply independent confidence intervals.

Camera positions and estimated pedestal centers are three-dimensional metric vectors in their shared episode frame. Pair distances are scalar metres. Require every pedestal gap to be at most 0.30 m and each selected camera baseline at least 0.35 m. Visual centers use a dimensionless 0–1000 horizontal scale with tolerance 250.

\[
 b_{ij}=\|c_i-c_j\|_2,\quad d_{ij}=\|p_i-p_j\|_2.
\]

~~~python
baseline=math.dist(x["camera"],y["camera"])
gap=math.dist(x["pedestal"],y["pedestal"])
~~~

On 214855 the A–C baseline and gap were 1.0465 m and 0.0408 m. B–C measured 0.5390 m and 0.0255 m. The shared station C links the identity and context pairs. This assumes one assembly in the cluster and cannot separate nearly coincident assets.

Completion requires the archived and current checks, every seed probe and all three repeat gates to agree on completion. Each gate requires all six supported and visible parts. On 214855 zero of three new joint checks passed despite three positive action proposals. See README for inputs and replay. Future work should calibrate these heuristic tolerances on separate measurements.

