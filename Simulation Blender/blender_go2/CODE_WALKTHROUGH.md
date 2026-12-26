# Assembly walkthrough

Run bash run.sh as described in README.md. The wrapper checks readable inputs and launches Blender in a separate background process. Python reads only named archive members. No Xacro code is executed.

1. load(path) checks the pinned SHA256 and reads scalar properties, the original travel start and eight DAE assets. Joint axes and mirrored cover orientations follow leg.xacro. The VLP16 stack uses its authored numeric Z heights despite the Y_UP metadata. A malformed STL_BINARY label is normalized in memory.
2. dae(data) selects position indices from interleaved streams and removes 51 repeated triangles across the unique meshes. Sorting is used for comparison only.

    keep = np.unique(np.sort(faces,axis=1),axis=0,return_index=True)[1]
    return xyz,faces[np.sort(keep)]

3. plan(c,start,meshes) produces local joint tuples. build(hall,data,out) links meshes to empties, locks other channels and adds local rotation limits.

    limit = obj.constraints.new("LIMIT_ROTATION")
    limit.owner_space = "LOCAL"

4. Blender evaluates world matrices. A lower leg more than 3 mm from the floor aborts export. Check the portrait and rig.json before animation. The independent laptop calculation found zero minimum height for all four legs. Rendering remains unverified. Future IK should control the same hierarchy.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Affine coordinates and topology | Matrix and unique indices | rig.py | dae | 12-34 | NumPy
Initial planar pose | Read travel row | rig.py | load | 36-52 | csv
Foot clearance and joint bounds | Symmetric stance | rig.py | plan | 54-75 | math and NumPy
Parent transformations and rotation constraints | Local axes | rig.py | build | 77-116 | bpy
Mesh placement and contact | World vertex heights | rig.py | build | 117-145 | bpy and mathutils
Portrait direction | Camera tracking | rig.py | build | 146-155 | mathutils and Cycles
Independent FK | Accumulate rotations | check.py | module | 12-24 | NumPy
