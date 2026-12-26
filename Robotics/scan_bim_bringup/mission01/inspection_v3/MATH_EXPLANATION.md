# Identity and corrective inspection

Assume one episode, synchronized RGB-D data and rigid camera poses. For three OCR trials let $n=\sum_{i=1}^3 1[t_i=\mathrm{P01}]$. Here P01 denotes the exact string P-01. Accept at least two matches. Any other valid tag takes priority for manual review. Two matches and one unreadable trial pass, while two matches and P-02 trigger review. Trials are correlated.

~~~python
tags = [r["tag"] for r in trials if r["tag"]]
other = next((t for t in tags if t!="P-01"),None)
~~~

For camera positions $c_i\in\mathbb R^3$ in metres require all three distances $\|c_i-c_j\|_2\ge0.35$ m. All estimated pedestal positions must agree within 0.30 m. Stations at 0, 0.6 and 1.2 m on one axis pass. A fourth view allows $\binom{3}{2}=3$ triples containing the new station. The first eligible triple receives joint review. No search for a favorable model verdict occurs.

Each of six groups must be visible and supported by the 64-phase voxel test. Missing support feeds back to navigation. Four CHECK attempts or 72 decisions bound the search. Exhaustion cannot grant approval.

## V3.1 progress

Let $s$ be estimated trail progress in metres. After CHECK, reset the idle count to zero and store $b=s$. At each choice, if $s>b+0.25$ reset both variables to the new baseline and zero count. Otherwise increment the count and stop at 12. For example, two turns followed by a decision at 32.4 m with baseline 32.7 m produce count 3, even if the old approach count reached 8. This does not relax physical motion guards.

## Recorded V3.1 run 214855

For A and C, the Euclidean camera baseline was $1.04646$ m and the inferred pedestal separation was $0.04080$ m. These satisfy the minimum baseline of 0.35 m and maximum separation of 0.30 m. The two camera positions and two pedestal estimates are each vectors in $\mathbb R^3$ in the same recorded frame.

~~~python
import math
baseline = math.dist(a["camera"], c["camera"])
gap = math.dist(a["pedestal"], c["pedestal"])
~~~

The exact P-01 counts were 2, 0 and 3 out of three. Three identical erroneous B readings demonstrate that low entropy is insufficient for identity.
