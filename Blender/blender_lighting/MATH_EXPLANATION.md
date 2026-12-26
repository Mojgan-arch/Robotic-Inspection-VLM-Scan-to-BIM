# Surface variation and visibility

All positions use metres. Each finish contains a linear RGB triplet, dimensionless metallic and roughness values, an object-space noise scale in inverse metres and a bump distance in metres. Stage 1 and 2 meshes have unit scale.

For noise $n$ in $[0,1]$ the linear ramp uses $u=\mathrm{clamp}((n-0.24)/0.52,0,1)$. For base colour $C\in[0,1]^3$ and contrast $a$, interpolate between the channel-clipped endpoints $C(1-a)$ and $C(1+a)$. Floor red at $n=0.5$ is 0.29 with endpoints 0.1972 and 0.3828.

    e.position = .5+.26*k
    e.color = (*(min(1,x*(1+k*contrast)) for x in color),1)

Roughness is $r-0.13+0.26n$ for textured presets. Floor roughness spans 0.38 to 0.64. A second noise field perturbs shading normals without moving vertices. Strength 0.32 and floor distance 0.0012 m are visual controls.

    remap.inputs["To Min"].default_value = rough-.13
    remap.inputs["To Max"].default_value = rough+.13

A rectangular emitter has area $A=wh$. One ceiling panel has $4.2\times1.1=4.62$ square metres. Its nominal power density is $780/4.62=168.83$ watts per square metre. Cycles computes illumination including orientation, visibility and bounce. These parameters do not measure floor illuminance.

For a camera at $o$ and target $p$, both three-vectors, $d=p-o$. The pump plate centre probe gives $d=(0.95,2.83,-1.18)$ m. For triangle vertices $a,b,c$, solve $o+td=a+x(b-a)+y(c-a)$. A hit requires $0<t<1$, $x,y\ge0$ and $x+y\le1$. The test ignores near-parallel triangles and probes 0.008 m in front of the plate face.

    u,v = b-a,c-a
    h = np.cross(d,v)
    x,y,t = dot(s,h)/det,dot(q,d)/det,dot(q,v)/det

The test covers the 20 building meshes. Nine probes cannot establish visibility at every pixel. Future validation should inspect the rendered plate crop.
