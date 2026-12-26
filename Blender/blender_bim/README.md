# Stage 7 | Pump 01 scan-to-BIM visualization

This standalone 16-second insert follows the Stage 6 inspection replay. It separates observations, geometric inference and the exported deliverable. All captures come from simulation. The reconstruction uses D455 depth from stops A, B and C. Stage 6 Velodyne rays are a separate visualization.

| Frames at 24 fps | Evidence on screen |
|---|---|
| 1-96 | Fused subset in cyan |
| 97-168 | Six component groups including a tentative coupling |
| 169-264 | Fitted box and axial profiles appear as coloured outlines |
| 265-384 | IFC4 product meshes replace outlines in groups |

## Reproduce

From the repository root with the project Python environment including NumPy, IfcOpenShell and the existing reconstruction dependencies, run

    python -B src/scan_bim/blender_bim/prepare.py
    python -B src/scan_bim/blender_bim/test_bim.py

The pinned run outputs/integrated_bim/fresh_v3819m66 supplies scan_A/B/C.npz, parameters.json, fit.json, transform.json and P01.ifc. Preparation writes cloud.npy, geometry.json and a copy of P01.ifc under outputs/blender_bim. Keep these together with scene.py and run.sh when packaging. No evaluation reference enters the scene.

On the Ubuntu lab machine extract Go2_BIM_07.zip into a writable directory and run bash run.sh there with Blender 5.3.1 on PATH. The bundle needs only Blender and its bundled NumPy. Each invocation creates a separate BIM_* directory with P01_Reconstruction.blend and four 1440 x 810 PNG previews. Open the blend and press Space. Render Animation produces a 1920 x 1080 PNG sequence under frames. Video encoding and joining to Stage 6 are separate steps.

## Validation and limits

The laptop checks passed for 16,521 displayed samples from 49,253 assigned cells, 16 profiles, 11 distinct product IDs and the projected IFC bounds at 35 angles. The mesh contains 2,260 triangles. Product bounds differed from profile bounds by at most 0.498 mm. This compares representations of the same fit. It cannot establish physical accuracy or approval. Mesh properties preserve identifiers and curves store parameter snapshots. Editing them does not regenerate IFC. Next review the four renders for caption contrast, occlusion and transitions before rendering the sequence.
