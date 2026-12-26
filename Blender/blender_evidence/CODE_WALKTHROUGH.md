# Implementation walkthrough

Run preparation and lab playback as documented in README.md. Python zipfile opens the pinned experiment. NumPy loads only the required fields with pickle disabled. No archived code is run.

1. build(path) reads choices 00 through 32 from the interrupted run and 33 through 43 from the resumed run. It ignores the duplicated choice 32 and uses choice_38_retry1 for the missing answer. Only completed answers in the recorded option set are accepted.

    if not e.get("answer"):
        key += "_retry1"
        e = json.loads(z.read(base+key+".json"))

2. The resumed archive contains the retained A and new B and C. The program validates sensor timestamps, saves cropped clouds and copies original images. Three offline tests cover the decision stream, sensor assets and event boundaries.
3. overlay(scene,meta) creates camera-parented geometry and packed emissive image materials. The decision panel moves away from the top of the route in the plan view. Laser points and sampled rays are parented to Go2. Blender evaluates visibility keys at inclusive frame boundaries.

    cloud.location = (.2,0,.1177)
    sweep.location = cloud.location

4. main(folder) loads each source scene, checks the camera and markers and exports independent copies. The final status uses the archived mission and identity result. Formal approval was false. Review the four rendered previews on the lab host before encoding video. Do not treat synthetic overlays as sensor observations.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Time mapping | Monotonic search and retry selection | prepare.py | build | 10-34 | NumPy
Sensor alignment and range | Timestamps, norm and azimuth | prepare.py | build | 35-51 | NumPy
Inclusive intervals | Boolean visibility keyframes | replay.py | window | 7-11 | bpy
Projection | Camera-local panel and text scaling | replay.py | overlay | 31-71 | bpy
Decision intervals | Frame span calculation | replay.py | overlay | 73-82 | Python
Angular sweep | Octahedra and sampled rays | replay.py | overlay | 83-117 | NumPy and bpy
Marker checks | Camera and scan validation | replay.py | main | 124-149 | bpy
