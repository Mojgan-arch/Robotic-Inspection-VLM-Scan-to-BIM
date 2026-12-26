# Validation mathematics

Each episode holds three RGB arrays (480 by 640 by 3 bytes after reshape) and three point arrays with three metric coordinates per point. Compare SHA-256 digests of the raw array bytes, episode IDs and archive bytes. For episodes a and b with RGB and depth digest sets R and D, reject reuse when

\[
 H_a=H_b\lor e_a=e_b\lor R_a\cap R_b\ne\varnothing\lor D_a\cap D_b\ne\varnothing.
\]

~~~python
return (a["archive"]==b["archive"] or a["episode"]==b["episode"] or
        any(set(a[k])&set(b[k]) for k in ("rgb","depth")))
~~~

For example, one shared depth array suffices for exclusion even when every RGB byte stream differs. Distinct digests alone cannot establish independent acquisition.

For each registered trial i, reviewer target identity is a Boolean and coverage is a six-dimensional Boolean vector. The reference event and prediction are

\[
 y_i=t_i\land\bigwedge_{k=1}^6 v_{ik},\qquad
 \hat y_i=[s_i=\mathrm{FINISHED}]\land[d_i=\mathrm{COMPLETE}].
\]

~~~python
expected=truth["target"] and all(truth["visible"].values())
valid=pred["state"]=="FINISHED"
passed=valid and pred["decision"]=="COMPLETE"
~~~

The upstream geometric thresholds remain in component_grounding. At least one protocol per component must provide a qualifying pair, alongside topology, prior identity and geometry safeguards. A missing visible component makes a completion a false positive even if identity is correct.

For N trials let TP, FP, TN and FN count mission outcomes. All rates are dimensionless.

\[
 R=TP/(TP+FN),\quad F=FP/(FP+TN),\quad
 A_{part}=\frac{\sum_{i,k}[s_i=\mathrm{FINISHED}][v_{ik}=\hat v_{ik}]}{6N}.
\]

~~~python
components+=sum(pred["verified"][k]==truth["visible"][k] for k in PARTS)
~~~

Only finished rows enter this numerator. For an illustrative two-trial batch with one true completion and one incorrect completion, recall and false completion rate both equal 1. Eleven matched flags yield 11/12 or 91.7 percent. The example is hypothetical. Missing positive or negative classes yield undefined rates. Development coverage of 6/6 in both recordings supplies no holdout denominator. See README for acquisition, assumptions and future validation.
