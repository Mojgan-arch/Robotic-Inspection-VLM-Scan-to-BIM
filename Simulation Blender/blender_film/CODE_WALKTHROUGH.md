# Stage 8 | Code walkthrough

1. run.sh checks the lab layout and optionally constructs the BIM input. film.py runs outside Blender with standard Python. select_sources(base) groups the two Stage 6 files by directory. Inspect printed paths if several takes exist.
2. timeline() maps each output number to a camera, source frame, label and easing coefficient. main(mode) filters preview rows, hashes the scripts and blend contents for cache selection and writes edit.json. Cache identity excludes drivers, Blender versions and unpacked external resources. Use a fresh extraction directory after changing those.
3. render(job,out) batches rows by camera to avoid reopening scenes at every cut. It checks capture markers and source length. device(scene) selects the backend. title(scene) adds camera-relative emissive geometry for the opening only. camera(cam,label,t) adjusts the local follow pose after Blender evaluates each frame.

        cam.rotation_euler = (inv @ Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()

4. A temporary PNG becomes a numbered frame after header, dimensions and end marker checks. These are structural checks. For a damaged frame remove only the affected numbered PNG and rerun. FFmpeg reads numerical order and ffprobe checks each stream before publication to its local filename.

        tmp.replace(out/f"{n:04}.png")

5. Run python3 -B test_film.py with FFmpeg and ffprobe. The tests compare the edit to the copied Stage 6 evidence.json, reject incomplete source pairs and exercise encoding and truncated-frame detection. They do not execute bpy. Review the lab previews before the full pass.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Frame mapping and cubic ease | Expand shot intervals | film.py | timeline | 20-26 | Python
Aspect ratio | Inspect PNG dimensions | film.py | valid | 39-47 | struct
Spatial resampling and rate | Encode and verify streams | film.py | encode | 49-65 | FFmpeg and ffprobe
Preview subset | Select output indices | film.py | main | 67-99 | Python
Orthographic coordinates | Scale slate by view width | render.py | title | 26-51 | Blender
Camera basis | Target vector to rotation | render.py | camera | 53-60 | mathutils
Temporal sampling | Apply source frame before camera | render.py | render | 62-104 | Cycles
Coverage | Check each scan interval | test_film.py | FilmTests.test_edit | 5-14 | unittest


## Revision 8.1 | Overlay compensation

Call reframe(cam) once per loaded Rear scene. Only camera children in the recorded evidence collection are scaled. World-space laser returns stay attached to Go2. The new test executes the function on a mock panel twice to check that projection is preserved without accumulating scale.

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Perspective scale | Compensate for focal length | render.py | reframe | 106-113 | Blender
Projection invariance | Compare focal length times offset | test_framing.py | FramingTests.test_hud | 6-17 | unittest


## Historical implementation (8.2 and 8.3 ranges refer to those releases)

## Revision 8.2 | Camera and reuse

layout.shot(label,t,x,y) returns a world eye and target. render.camera(cam,label,t) reads the animated parent after frame_set. The Stage 6 camera remains parented so its overlay follows automatically. test_layout.project(eye,target,p) independently projects local test boxes using the archived walk.

film.reuse(old,out,job) runs only for final output. legacy.bin contains the exact concatenated 8.1 film.py and render.py bytes from the released ZIP for reconstructing its cache key. It is read as data only. The new digest includes layout.py. The older manifest must match before any copy. Each accepted frame uses a temporary destination and rename. Reuse never writes inside the original directory.

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
World trajectory | Eye and target | layout.py | shot | 2-13 | Python
Projection | Optical depth and axes | test_layout.py | project | 7-15 | math
Visibility bounds | Route corners | test_layout.py | Layout.test_bounds | 18-40 | unittest
Frame partition | Copy unchanged views | film.py | reuse | 108-124 | Python


## Revision 8.3 | Environmental composition

navigation_hud(scene) records the source coordinates once. render(job,out) adds the depth-scaled shift only during Follow and Turn so the scan insets retain their space. The optional laptop script check(path) reads static triangles using hall.load, filters segment bounds, then calls blocked(tris,origin,end). NumPy handles vector operations. The custom test counts intersections with the building only. The animation consumes layout.py directly and never consumes test geometry.

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Film-plane width | Depth-dependent horizontal shift | render.py | navigation_hud | 114-125 | Blender
Segment intersection | Barycentric parameters | sightlines.py | blocked | 10-21 | NumPy
Visibility sampling | Pose and target enumeration | sightlines.py | check | 23-44 | NumPy


## 8.4 | Render sequence

film.main(mode) hashes the evidence manifest and graphics module with scene inputs. The former reuse function and navigation_hud are retired. After opening each source, Display(s,view) removes superseded captions in memory and keeps packed RGB planes. Blender evaluates the rig before display.draw(frame,label). Text uses a system bold face when available and fits its measured bounds. The projected pointer is drawn only for A and C. Display.bim(frame) switches to a side-by-side presentation for the last 72 frames. The renderer visits each scene in ascending frame order so the final display transform can safely clear visibility animation in memory.

    bpy.context.view_layer.update()
    display.draw(frame,label)

Run python -B -m unittest discover from the extracted folder with NumPy and FFmpeg. The optional sightline script uses the repository. poses.csv is the archived walk XYZ-planar pose table (x, y, yaw) for independent camera checks. The NPY snapshots supplied with the ZIP support the marker tests. Neither is used to generate new observations.

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Centroid preservation | Scale six-vertex groups | graphics.py | returns | 18-28 | NumPy
Screen units | Image width at depth | graphics.py | Display.unit | 66-68 | Blender
Typography | Bound measured height and width | graphics.py | Display.text | 96-112 | Blender
World projection | Locate rig mount and draw pointer | graphics.py | Display.link | 120-134 | bpy_extras
Event lookup | Latest decision and scan interval | graphics.py | Display.draw | 136-171 | Python
Comparison | Camera-relative object offsets | graphics.py | Display.bim | 173-195 | mathutils
