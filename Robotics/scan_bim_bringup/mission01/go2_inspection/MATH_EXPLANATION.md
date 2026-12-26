# Geometry and inspection criteria

All travel coordinates use the nominal bypass frame in metres. Starting at (19.85,18.2) with heading pi radians, the robot follows the west return, merge and south corridor and then (3,6), (4,6), (5,6). The nominal translation is

\[
L=18+\sqrt{0.8^2+3^2}+9.2+3.95\approx34.25\ \mathrm{m}.
\]

The heading at each station is atan2 of the remaining y and x offsets to the nominal aim point (4.5,8). At B this is about 1.326 radians. Travel uses the existing 0.85 m lookahead and scan feedback. The aim point is a navigation prior. Plate text must come from the image.

Each D455 cloud has N rows and three coordinates in metres. For a normalized quaternion with scalar w and vector cross-product matrix K, rotation is

\[
R=I_3+2wK+2K^2,\quad p_{odom}=Rp_{camera}+t.
\]

An identity quaternion leaves only translation. Pixel colors are associated using calibrated forward-axis projection. The existing fusion code fits the brown pedestal. In the aligned frame, search within 0.32 m of the horizontal center and 0.055 m of the near face, between -0.19 and 0.02 m relative to its top. A patch needs 160 selected pixels, minimum width 40 pixels, height 12 pixels, fill above 0.28 and a four-pixel margin. Fourfold replication helps display small glyphs without adding optical detail.

```python
world = xyz@(np.eye(3)+2*w*skew+2*skew@skew).T+pose[:3]
mask = (abs(u)<.32)&(abs(v)<.055)&(h<.02)&(h>-.19)&(r>140)&(g>120)&(b<100)
```

For distinct RGB hashes require two P-01 readings with camera baseline at least 0.35 m and pedestal midpoint separation at most 0.30 m. Conflicting codes require review. The detector assumes one tagged foreground pedestal and stable scan odometry.

A class needs at least 30 pooled centimetre cells, shared fraction at least 0.30 and a VISIBLE model judgement. The original base scored 0.3059 across 14844 cells. This narrow margin makes sensitivity to occlusion important. Completion requires all six classes, matching identity, consistent pedestal registration and a COMPLETE proposal.

```python
coverage = all(a[k]=="VISIBLE" and p["cells"]>=30 and p["shared"]>=.30 for k,p in parts.items())
```

## Sensitivity to the voxel origin

For each of N aligned measured points in metres, hold the three-dimensional geometry and part labels fixed. Change the quantization origin using the dimensionless vector f.

\[
k_i(f)=\lfloor p_i/0.01+f\rfloor,\quad f\in\{0,0.25,0.5,0.75\}^3.
\]

The implementation translates a temporary array before pooling. This yields 64 deterministic grids of identical 10 mm spacing, including the original floor convention and a centered convention. A point displaced by plus or minus 0.02 mm across zero maps to indices 0 and -1 originally. Both map to 0 with half-cell centering. The fitted front and top reference planes coincide with y and z zero. All four failures had zero offset on both axes.

```python
_, ids, seen = fusion.pool(points + np.asarray(phase)*.01, views, labels)
common = int((hits >= 2).sum())
```

For the base, the original ratio is 4253/15646 = 0.27183. Centering gives 5225/12424 = 0.42056. The median is 0.41927. The post-run screen asks for a centered pass, a median of at least 0.30 and more than 32 passing grids per class, plus the original visibility, plate and alignment requirements. This exploratory rule was chosen after observing the failure. The 60/64 count measures sensitivity, not a probability of success or an independent validation set.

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
