# Paired ablation mathematics

## Fixed episode and paired outcomes

Let $Y=(0,1,2,2)$ represent absence, first sighting and two repeats. The $4\times4$ matrix of discrete codes has one row per arm and one column per view. A code of 3 denotes uncertainty. Missing or invalid responses remain in the denominator. Exact agreement is $A_a=\sum_{i=1}^{4}1[c_{ai}=Y_i]/4$. Visibility merges codes 1 and 2. Thus [0,1,1,1] scores 50% exact and 100% visibility.

~~~python
hits=[int(c==y) for c,y in zip(codes,ref.values())]
visibility=sum(c in (0,1,2) and (c>0)==(y>0) for c,y in zip(codes,ref.values()))
~~~

For binary factors memory and guide, paired memory effects in percentage points are $100(A_{10}-A_{00})$ and $100(A_{11}-A_{01})$. Their difference is the interaction. Both effects and the interaction are zero on these four views. A separate branch replay gives $100(4-2)/4=50$ points for the deterministic gate. Directional guidance and the full hierarchical gate are different interventions.

~~~python
return 100*(results[a]["correct"]-results[b]["correct"])/len(ref)
~~~

## Geometry and coverage

For 0.03 m occupied voxel sets $P,Q$, $J=|P\cap Q|/|P\cup Q|$. The three pairwise IoUs share views. Their arithmetic mean changes by 0.4107. Pair AB alone changes from 0.3121 to 0.6199.

~~~python
before,after=fusion["before_AB_AC_BC"],fusion["after_AB_AC_BC"]
gain=stats.mean(after)-stats.mean(before)
~~~

For each component use three unitless semantic fractions and a repeated-voxel fraction. Require two fractions at least 0.60 and overlap at least 0.30. A side connector with [0.586,0,0.941] fails at 0.60 and passes at 0.55. This sensitivity does not justify changing thresholds after inspection.

For three target parts the mean visibility difference is $100(0.725233-0.7023)=2.29$ percentage points. The comparison uses a fixed shortlist except in the separately constrained height condition. Novelty is in degrees. The geometric score weights visibility by 0.75 and novelty normalized at 45 degrees by 0.25. It favors the optimizer that directly maximizes it.

Completion requires verified identity, six supported parts and six accepted component reviews. An empty set of required components is rejected. No confidence interval or significance claim is inferred from one route.
