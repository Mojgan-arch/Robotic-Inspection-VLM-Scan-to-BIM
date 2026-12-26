# Implementation walkthrough

Run the commands in README.md with the original lab ZIP. The standard library reads selected members in memory. The script never executes archived code. A mismatched digest stops the import before scene creation.

1. load(path) parses inspection_v3_1/guided.sdf with ElementTree. Iterating visual elements excludes duplicate collision surfaces.
2. geometry(v, archive) reads the simple positive-index OBJ subset or generates eight box corners and six quads. pose(node) checks the translation-only assumption. The importer validates coordinates and indices before passing them to Blender.
3. summary(rows) computes independent source totals. Expect 221 visuals and 46,302 faces. Check mode ends here.
4. build(rows,lights,out) resets only a background process, creates one collection per model, shares materials by diffuse and emission values and requests two Cycles renders. Blender performs mesh validation, shading and file serialization.

    mesh.from_pydata(points,[],faces)
    mesh.update()
    if mesh.validate():
        raise ValueError("Invalid mesh "+name)

A failed render can leave a partial directory. Check for HALL READY and review both PNGs before adding Go2. The importer targets this exact scene. Future scenes with scaling, relative frames or texture coordinates require an extended parser.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Zero orientation | Reject rotations | hall.py | pose | 11-15 | Python
Box half extents and index conversion | Generate corners and polygons | hall.py | geometry | 17-30 | Python
World translations | Add three offsets and validate | hall.py | load | 32-53 | ElementTree
Axis bounds | Per-axis extrema | hall.py | summary | 55-58 | Python
Metric geometry | Construct mesh and materials | hall.py | build | 60-90 | bpy
View orientation | Track target and render | hall.py | build | 91-119 | mathutils and Cycles
