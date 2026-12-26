# Quantifying evidence stability

Each image yields three categorical outputs. A complete matching string is an ID. UNKNOWN, INVALID and ERROR distinguish explicit abstention, malformed output and failed inference. These states remain separate for entropy. A valid-looking ID on a truncated plate is unsupported even if the hidden digits would happen to match.

## Empirical support and entropy

Let $n_s$ count state $s$ and $p_s=n_s/3$. For valid labels $L$ the top support is $S=\max(\{n_l:l\in L\}\cup\{0\})/3$. It is a dimensionless fraction. The empirical entropy in bits is $H=-\sum_{s:n_s>0} p_s\log_2 p_s$. Three observations imply $0\le H\le\log_2 3$. Support estimates agreement under mixed decoding settings. It is not a probability that the ID is correct.

~~~python
counts=Counter(states)
ids=[k for k in counts if k.startswith("P-")]
entropy=-sum(n/3*math.log2(n/3) for n in counts.values())
votes=max((counts[k] for k in ids),default=0)
~~~

For P-01, P-01, ERROR, support is 2/3 and entropy is 0.9183 bits. For three ERROR outputs entropy is zero and support is zero. For P-01, P-01, P-02 the entropy is again 0.9183 bits but the conflicting valid IDs force review.

## Decisions and selective risk

At threshold $m\in\{1,2,3\}$ accept an image ID only if exactly one valid identity was observed and its count reaches $m$. Let $A$ be the number of accepted inputs among $N=17$ and $W$ the number of incorrectly accepted inputs. Coverage is $A/N$ and selective error is $W/A$ when $A>0$. For instance 12 accepted images give 70.59 percent coverage. The denominator includes five inputs that should not supply an ID.

~~~python
tag=ids[0] if not conflict and votes>=minimum else None
~~~

The paired rule requires distinct source stations and distinct image hashes. Different reductions from one frame fail independence. If the two accepted labels disagree the outcome is HUMAN_REVIEW. Missing or unstable evidence triggers REINSPECT unless valid IDs conflict.

## One versus rest

For each pump, TP is a correct acceptance, FP is an erroneous acceptance of that ID, and FN includes readable positives withheld by the vote. TN includes rejected negative inputs, also when the reader failed. Report errors separately to avoid mistaking inference failure for explicit abstention.

$P=TP/(TP+FP)$, $R=TP/(TP+FN)$ and $F_1=2TP/(2TP+FP+FN)$. Undefined ratios are null. For one true positive, one false positive and one false negative all three scores equal 0.5.

~~~python
precision=ratio(tp,tp+fp)
recall=ratio(tp,tp+fn)
f1=ratio(2*tp,2*tp+fp+fn)
~~~

See README.md for measured counts and the experimental design.
