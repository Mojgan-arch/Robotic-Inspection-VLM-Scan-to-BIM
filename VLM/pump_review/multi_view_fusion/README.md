# Multi-view semantic fusion – Readme

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../README.md).

## Multi-view fusion of the simulated assembly

The local Qwen3-VL detections sometimes merge adjacent housings or assign opposite functions to the same cylinder. Use the D455 surfaces to propose six regions, then check whether compatible labels cover the regions. This is a run-specific hybrid method. The system uses the automatic detections and known equipment layout. It does not use manually drawn review boxes, simulator truth, IFC coordinates or Velodyne returns.

Run from the repository root with Python and NumPy. Keep the outer archive and the local model detections in outputs/vlm/mission01/qwen3_vl. No running ROS session or GPU is needed for this step.

~~~powershell
Set-Location D:\Github_Multi-Robot-Scan-to-BIM-VLM
.venv\Scripts\python.exe -B src/scan_bim/pump_review/test_fusion.py
.venv\Scripts\python.exe -B src/scan_bim/pump_review/fusion.py "$HOME/Downloads/Telegram Desktop/bypass_20261221_015443.zip"
~~~

Open outputs/vlm/mission01/fusion/viewer.html locally. Drag to rotate and use the wheel to zoom. Select components and minimum camera count separately. The letters in the panel describe compatible box coverage, independent of how many cameras observed a cell. assembly.ply has all surfaces, multi_only.ply retains two or more views and the other PLYs isolate labels. Coordinates are metres relative to the midpoint of the front top edge of the base. X runs right along the assembly, Y points away and Z up. RGB stores display colors. The label and views fields store category and geometric support. fusion.json includes transforms, observed spans and overlap statistics.

| ID | Candidate | Cells | At least two views | Compatible boxes |
|---|---|---:|---:|---|
| 1 | Common base | 14844 | 4541 | ABC |
| 2 | Pump casing and support | 14835 | 5759 | ABC |
| 3 | Drive housing and support | 19327 | 10242 | C |
| 4 | Shaft or coupling | 727 | 529 | C |
| 5 | Side connection | 2505 | 1505 | AC |
| 6 | Upper connection | 1560 | 739 | AC |
| 0 | Disputed boundary | 16 | 16 | None |

There are 53814 observed cells and 23331 with multi-view coverage. View B calls the drive a second pump casing. View C supplies the compatible motor and shaft labels. The geometry prior selects these hypotheses, without resolving the disagreement independently. The top connection cannot establish valve type. Blue pipe runs, occluded faces and most non-orange components are excluded. The clouds are partial surfaces, unsuitable for direct volume or certified BIM dimensions. Next acquire a reverse view if full coverage is required and evaluate independently annotated components before generalizing.


