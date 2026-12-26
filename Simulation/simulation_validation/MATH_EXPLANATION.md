# Normal contact

For surface point $p$ in metres and nonzero test direction $d$, define $u=d/\|d\|$. Gravity is $9.81u$ metres per second squared. The sphere starts at $p-0.55u$. Its radius is 0.05 m, so the expected supported centre is $q=p-0.05u$. On the floor the centre drops from 0.55 to 0.05 m. For the ramp $z=0.2(16.7-y)$ the inward direction is proportional to $(0,-0.2,-1)$.

For each of two samples $x_i$, require $\|x_i-q\|\le0.02$ m. Also require $\|x_2-x_1\|\le0.005$ m. For heights 0.051 and 0.052 m at the intended XY, the errors are 0.001 and 0.002 m and the drift is 0.001 m. In Python use math.dist(sample, target). These are diagnostic tolerances. The method assumes a stationary surface and no intervening geometry. Inclined gravity tests contact separately from sliding.

### Open roof inspection view

The roof spans \(9.00-8.85=0.15\) m vertically. Removing its visual leaves the underside collision at \(z=8.85\) m. The existing upward probe target remains unchanged.

The lab screenshot confirms visual occlusion by beams. It provides no measured contact positions for the error calculation.

The observed free control at \(z=-14698.5\) m started at 22 m, giving downward displacement \(22-(-14698.5)=14720.5\) m. This control is outside the building and cannot establish floor contact.

### Lab collision results on 2026-12-18

The largest reported error was \(0.0005\,m=0.5\,mm\), or \(100(0.0005/0.02)=2.5\%\) of the position tolerance. A printed zero can include rounding. This measures simulated sphere placement, not BIM reconstruction accuracy.
