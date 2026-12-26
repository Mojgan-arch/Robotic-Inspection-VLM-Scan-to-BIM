# Implementation walkthrough

Run bash run.sh in the extracted stage directory. The shell selects a unique Stage 2 scene. run(source,final) loads it in a background process with embedded scripts disabled. The original file is never the save target.

1. finish(name,params) builds Principled materials. Object coordinates keep noise attached to moving links. Blender evaluates noise, colour interpolation, roughness and normal perturbation.
2. style(scene) assigns hall finishes by part ID. GROUPS follows the original COLLADA triangle blocks after Stage 2 duplicate removal. For example, 2053 retained calf triangles represent the black foot and 6512 represent the casing. Identical counts cannot detect reordered faces. Use the original rig.

    indices.extend([i]*count)
    mesh.polygons.foreach_set("material_index",indices)

3. lighting(scene) excludes the old point lights from rendering and adds twelve ceiling panels and four accent panels. The interior camera looks below the roof structure. The new pump camera avoids the foreground column. Plate materials are preserved.

    obj.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()

4. run compares mesh and empty world transforms, saves a copy, renders three PNGs and writes JSON. Review the PNGs before animation. The independent laptop check detected part06 on the old plate centre ray and zero blockers on all nine new probes. Lab renders remain pending.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Surface parameters | Linear RGB and scales | lighting.py | FINISH | 6-24 | Python
Noise and interpolation | Colour ramp, roughness and bump | lighting.py | finish | 39-84 | Blender nodes
Face partition | Index array | lighting.py | style | 86-103 | bpy
Direction and panel size | Track local negative Z | lighting.py | lighting | 105-144 | mathutils
Transform invariance | World matrix comparison | lighting.py | run | 146-158 | bpy
Triangle intersection | Vectorized segment test | check.py | obstruction | 10-25 | NumPy
