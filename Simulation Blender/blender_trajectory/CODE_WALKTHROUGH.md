# Playback implementation

Run the repository preparation and deployment commands in README.md. Python zipfile reads a pinned archive and NumPy reads capture timestamps without pickle. Custom code joins runs by saved metadata and keeps the original and resumed clocks separate.

1. load(path) checks the source chain. smooth(a) splits gaps before local weighting.
2. reconstruct(runs,times) returns frame rows and a timeline. Each row has a one-based frame, run index, simulation timestamp, XY, yaw and event. The capture branch anchors to a prior observation.

    events[key] = len(frames)+1
    for _ in range(HOLD):
        emit(left[1:],times[key],run,key)

3. save(path) hashes the CSV bytes. read(folder) checks the deployed pair. Blender apply(scene,rows,meta) writes three channels, with a constant transition immediately before the cut and linear interpolation elsewhere.

    point.interpolation = "CONSTANT" if point.co.x==cut-1 else "LINEAR"

4. Blender evaluates selected frames within 0.0001 numerical tolerance, saves a separate scene and requests three stills. The side view can be occluded and requires lab review. Inspect playback.json and the timeline markers before adding IK. The offline checks cover reconstruction consistency, hold duration, cut location and frame continuity. All four passed on the pinned data.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Clock provenance | Compare image timestamps | prepare.py | load | 12-33 | zipfile and NumPy
Gaussian window | Split and filter | prepare.py | smooth | 35-44 | NumPy
Heading and frame sampling | Unwrap, cut, holds and interpolation | prepare.py | reconstruct | 46-95 | NumPy and Python
Planar transform | Keyframe X Y yaw | animate.py | apply | 21-44 | bpy
Viewpoint and pose checks | Camera tracking and evaluation | animate.py | apply | 45-69 | mathutils and bpy
Map projection | Overview and detail | route.py | panel and module | 9-27 | SVG
