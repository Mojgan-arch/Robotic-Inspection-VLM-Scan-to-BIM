# Implementation walkthrough

Run the offline commands and lab wrapper in README.md. Python verifies the Stage 5 input digest. NumPy performs the vector calculations. Blender handles keyframe evaluation, visibility and Cycles rendering.

1. axes(p) computes planar headings. forward(p) alternates the cone projection and endpoint correction across a segment. build(path) pins the inspection holds and changes the post-A retreat to a turn.

    if end==cut-1:
        segment[:,:2] = segment[0,:2]

2. Stage 5 gait.steps, gait.foot and gait.leg_pose regenerate the twelve joint angles. verify.py evaluates mesh clearance and camera sight lines. The maximum measured foot clearance was 43.00 mm. At least two feet were within 0.01 mm of the floor at each sample.
3. main(path) clears earlier joint channels in memory and calls animate_walk.bake. The helper replaces the body action and checks selected frames. The stage removes camera bindings to prevent automatic changes.

    for marker in scene.timeline_markers:
        if marker.camera:
            marker.camera = None

4. camera(scene,name) builds the two camera objects. locator(scene) follows only XY. The saved copies use separate render paths. Verify that the ring is visible only in the plan view and that the rear camera remains active throughout playback. No live Blender result has yet been measured.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Heading and projection | Cone and endpoint passes | forward.py | axes, forward | 9-35 | NumPy
Segment gating and IK | Build pose channels | forward.py | build | 37-65 | NumPy and Stage 5
Progress validation | Both endpoint headings | forward.py | build | 66-81 | NumPy
Foot clearance | Mesh normal projection | verify.py | module | 10-20 | NumPy
Segment visibility | Triangle intersection | verify.py | blocked and module | 21-40 | NumPy
View transform | Orthographic and parent cameras | views.py | camera | 8-24 | bpy and mathutils
Plan locator | XY constraint | views.py | locator | 26-43 | bpy
Animation baking | Local Euler keys | ../blender_walk/animate_walk.py | bake | 17-56 | bpy
