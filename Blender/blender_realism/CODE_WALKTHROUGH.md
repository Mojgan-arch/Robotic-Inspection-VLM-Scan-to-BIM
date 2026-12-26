# Implementation walkthrough

Run bash run.sh in the deployed folder. The shell selects the Stage 3 input. Blender opens it in a background process with embedded scripts disabled. The Python standard library manages paths and JSON. Blender evaluates the shader graph and renders the previews.

1. shader(mat,name) modifies the original colour ramp and roughness range. It chains a floor bump or adds directional roughness noise. Cycles bevel shading softens selected equipment edges without changing silhouettes.
2. apply(scene) assigns indices to the pump mesh using object-local triangle centres. Slot zero is the original housing, one is steel and two is alloy. This depends on the unmodified Stage 1 coordinate convention.

    i = region(*face.center)
    face.material_index = i

3. watts(name) varies the overhead grid. A reduced world strength and local accents preserve highlights. Unsupported contrast looks fall back to the existing look.
4. main(path,final) checks every object transform after the update, saves an independent file and renders the three Stage 3 viewpoints.

    poses = {o.name:o.matrix_world.copy() for o in scene.objects}
    report = apply(scene)

The repository check found 4624 housing, 64 base and 240 coupling triangles. It also checks the roughness envelope and light names. This is a geometric and numerical check. Verify the scene under Cycles before using it for future animation.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Axial and radial masks | Face centre partition | realism.py | region | 22-29 | Python
Panel power | Row and column weights | realism.py | watts | 31-35 | Python
Reflection and colour | Principled and ramp parameters | realism.py | shader | 37-60 | bpy
Periodic joints | Triangle wave and normal perturbation | realism.py | shader | 61-85 | Blender nodes
Wear and highlights | Noise, remap and bevel | realism.py | shader | 86-110 | Cycles
Material assignment and exposure | Face slots and area power | realism.py | apply | 112-147 | bpy
Spatial invariance | World matrix comparison and export | realism.py | main | 149-180 | bpy
