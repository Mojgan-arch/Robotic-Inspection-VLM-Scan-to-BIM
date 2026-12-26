# Stage 7 | Code walkthrough

1. Run prepare.py from the project root. cloud() delegates registration and pooling to the existing export and fusion modules. It checks metadata and builds a deterministic display subset. primitives(fit) translates the archived refinement into local box and ring descriptors. Axis-aligned pipe branches use the sign of their unit axis to order radii.
2. extract() requests world geometry from IfcOpenShell, skips slabs and walls, converts vertices into the fit frame and checks ownership. It stores product classes, IDs and a checksum for the transferred IFC. The original model remains available for external BIM inspection.
3. bash run.sh invokes build() in background mode. The script checks the IFC digest before resetting the background scene. Blender supplies curves, text, materials, animation and Cycles. Custom code builds six-vertex point markers, camera-relative captions and a rotating orthographic camera. Each object uses inclusive visibility keys for playback and rendering.

        for frame,hide in [(start-1,True),(start,False),(end,False),(end+1,True)]:
            obj.hide_render = obj.hide_viewport = hide

4. Inspect the fitted curve and final product custom properties in Blender. The following assignments occur in separate loops.

        obj["parameters_m"] = json.dumps(p)
        obj["GlobalId"],obj["IFC_Class"] = item["guid"],item["kind"]

5. The script saves the full-resolution scene before reducing preview settings. If the hash test fails, restore the matching transfer bundle. For a new asset regenerate the payload and revise the fixed labels, counts and framing tests together.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Class quotas | Seeded sampling | prepare.py | cloud | 14-32 | NumPy
Profile midpoint | Branch intervals and radii | prepare.py | primitives | 34-52 | NumPy
Inverse rigid transform | World vertices to local rows | prepare.py | extract | 54-80 | IfcOpenShell and NumPy
Box edges and rings | Sample axial cross sections | scene.py | lines | 12-27 | NumPy
Inclusive intervals | Visibility keys | scene.py | show | 29-33 | Blender
Orthographic projection | Camera orbit | scene.py | build | 93-106 | Blender
Point offsets and timing | Markers and product reveal | scene.py | build | 124-147 | NumPy and Blender
Extent residual | Compare six extrema per product | test_bim.py | TestBIM.test_fit | 16-24 | NumPy
Camera margins | Project vertices at sampled angles | test_bim.py | TestBIM.test_view | 29-37 | NumPy

Run python -B test_bim.py with NumPy in the extracted bundle. These four checks cover data and geometry. Inspect previews on the lab machine separately because tests do not evaluate shading or typography.
