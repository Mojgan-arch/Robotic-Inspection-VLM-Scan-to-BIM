# Implementation walkthrough

Run the offline and lab commands in README.md. The offline stage reuses the Stage 2 mesh reader and checks Stage 4 CSV integrity. NumPy handles arrays and reductions. Custom code generates world foot anchors and solves each leg analytically. Blender consumes the resulting table without evaluating the lab archive.

1. generate(path) separates the resume cut and excludes capture holds from smoothing. clean(raw) bounds presentation changes. The first and last samples of each segment stay fixed.
2. steps(p) and foot(p,leg,edges) schedule diagonal pairs. leg_pose(p,leg,xy,lift,calf) rotates world targets into body axes, solves the joints and corrects for the calf surface.

    x,y = rot(-p[2])@(xy-p[:2])-[end*.1934,side*.0465]
    bottom = z+H+np.min(calf@normal)

3. read(folder) verifies walk.csv. bake(scene,rows,meta) replaces the root action in memory, retains the standing height and keys local Euler axes. The cut is constant and intermediate keys are linear.

    axis = 0 if key.endswith("_hip") else 1
    obj.rotation_euler[axis] = float(row[key])
    obj.keyframe_insert(data_path="rotation_euler",index=axis,frame=frame)

4. camera(scene) parents the side camera to Go2. main(path) saves a new scene and renders frame 164. The offline test checked all 1996 frames. Blender evaluates selected frames again with constraints. Check camera clearance and joint motion on the lab machine before movie production.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Planar projection | Gaussian and bounded corrections | gait.py | clean | 17-39 | NumPy
Joint triangle | Negative knee branch | gait.py | solve | 41-46 | math
Foot height | Forward check and mesh projection | gait.py | fk and leg_pose | 48-67 | NumPy
Stride phase | Distance and diagonal anchors | gait.py | steps and foot | 69-97 | NumPy
Limits and metrics | Segment scheduling and checks | gait.py | generate | 99-132 | NumPy
Pose channels | Local Euler keys and contact tests | animate_walk.py | bake | 17-56 | bpy
View orientation | Local tracking direction | animate_walk.py | camera | 58-70 | mathutils
