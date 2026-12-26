# Robust fusion and mission validation – Math Explanation

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../MATH_EXPLANATION.md).

## Phase64 decision in the current controller

The retrospective rule above now runs after acquisition. For component k and origin f define the dimensionless indicator

\[
B_{kf}=1[N_{kf}\ge30]1[m_{kf}\ge0.30],\qquad
S_k=B_{k,(0.5,0.5,0.5)}1[\operatorname{median}_f m_{kf}\ge0.30]1[\sum_f B_{kf}>32].
\]

N counts occupied cells and m is the shared fraction, defined as zero for an absent class. A tie fails. The centered reference prevents acceptance from favorable off-center grids alone. With a 0.42056 centered ratio, 12424 centered cells, a 0.41927 median and 60 passes, the tagged pedestal passes. Geometry cannot compensate for a missing tag. The earlier untagged base has median 0.4977 yet the final action remains REINSPECT.

```python
passes = sum(map(passed,samples))
return dict(original=samples[0], centered=centered, median=median,
            minimum=min(values), maximum=max(values), passes=passes,
            supported=passed(centered) and median>=.30 and passes>32)
```

The ensemble repeats pooling 64 times with fixed view labels. Systematic pose errors persist across offsets. These samples do not justify binomial confidence intervals.
