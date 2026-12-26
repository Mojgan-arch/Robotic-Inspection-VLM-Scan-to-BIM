# Shading and illumination model

The 13 overrides use linear RGB triples and unitless roughness, metallic and coat weights. Stage 3 object coordinates follow each link. For noise n in [0,1], textured metal and shell roughness is

$$r'=r+0.085(2n-1)+0.16\,\mathrm{clamp}((s-0.65)/0.13,0,1).$$

Here s is a second noise field sampled at object coordinates multiplied by (7,260,490) per metre. This stretches fine marks along local X. The pump at n=0.5 and s=0.715 has roughness 0.40. The marks affect highlights only.

    remap.inputs["To Min"].default_value = r-.085
    remap.inputs["To Max"].default_value = r+.085

For horizontal floor coordinates in metres, define $d(t)=|((t+1.5)\bmod 3)-1.5|$. The groove profile is $\min(1,\min(d(x),d(y))/0.005)$. A point 2.5 mm from a seam has value 0.5. The shader changes normals with a 2 mm distance parameter and 0.55 strength. No vertex moves. Vertical floor edges may show streaks.

    distance = op("MINIMUM",*axes,-1150,-600)

The shaft mask tests squared radial distance in square metres inside a bounded axial interval. A centre at (4.28,8,0.8) m passes for the first pump. The classification is specific to the source mesh.

    if center-.38 < x < center-.06 and (y-8)**2+(z-.8)**2 < .13**2:
        return 2

The ceiling sum is $(380+600+420)(2+2\times0.76)=4928$ W. Accent emitters add 538 W. Exposure of -0.32 stops multiplies scene linear values by $2^{-0.32}\approx0.801$ before display mapping. Cycles determines reflected radiance. Display brightness cannot be inferred directly from total power. Compare the three same-camera views before adjusting exposure.
