# Pump inspection evidence

A ChatGPT visual review of three simulated camera views identified a horizontal pump-like assembly, a possible motor and a common base. The axial connector is most visible in C. A second similar object appears at the right of A. The target number comes from the mission. No readable identifier confirms it.

Run from the repository root with Python 3 and NumPy.

~~~sh
python src/scan_bim/pump_review/review.py bypass_20261221_015443.zip outputs/vlm/mission01
~~~

The script reads the outer archive with its original run directory. It reproduces evidence.json, the original three PNGs and three ASCII PLY files using fixed review boxes. Open the supplied standalone review.html for the visual audit. It is a snapshot. Labels 1, 2 and 3 indicate pump housing, possible motor and base samples respectively. Each file uses its own camera coordinates. Do not concatenate them directly.

There are 722257 D455 samples and 97068 selected samples across views, including repeated surfaces. The outputs exclude simulator truth, preflight, trajectory and Velodyne. No local VLM was installed or trained. The boxes require new review for any other run. Next validate independent model proposals against these views and quantify pose alignment before BIM export.

## Automated local inspection

Run from the Windows repository root with the original 640 by 480 pixel PNGs in outputs/vlm/mission01. The Python standard library manages a temporary loopback Ollama process at port 11542. The portable runtime and downloaded qwen3-vl:4b model are under weights/pump_vlm. VLM_HOME may override this directory. No lab session is required.

~~~powershell
Set-Location D:\Github_Multi-Robot-Scan-to-BIM-VLM
.venv\Scripts\python.exe -B src\scan_bim\pump_review\test_local.py
.venv\Scripts\python.exe -B src\scan_bim\pump_review\automated.py
~~~

Open outputs/vlm/mission01/qwen3_vl/report.html. Each run replaces the three raw responses, detections.json and the self-contained HTML. The report embeds the original images. The separate automated directory records an exploratory qwen3.5:4b run with a prompt naming pump and motor. Its three pump answers were prompted and do not measure blind recognition. A visual check found an incorrect top motor description in A. The final qwen3-vl prompt omits both categories and receives one anonymous image per call. Neither method reads the manual regions, IFC, telemetry or evaluation truth.

Run 20261221_015443 produced pump-family labels in three views and 5, 4 and 7 proposals. These are repeated observations. The C shaft and base are plausible. The A body box includes adjacent equipment. The B top coupling and C motor pipe are questionable. Flow direction, exact pump type, valve function and identifier remain unverified. The first 1200-token attempts gave empty output. The completed run used 6144 output tokens as an upper limit. Next validate geometry before BIM use.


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


## Parametric reconstruction from visible surfaces

Reconstruct the simulated assembly as eleven independent solids using only outputs/vlm/mission01/fusion/assembly.ply. The input must retain the project ASCII header, metre coordinates, class column and level front-edge frame. The geometry stage reads no BIM file, simulator truth, manual boxes or camera poses. Python 3 and NumPy suffice. Run these commands from the repository root.

~~~powershell
Set-Location D:\Github_Multi-Robot-Scan-to-BIM-VLM
.venv\Scripts\python.exe -B src/scan_bim/pump_review/parametric.py
.venv\Scripts\python.exe -B -m unittest discover -s src/scan_bim/pump_review
~~~

Open outputs/vlm/mission01/parametric/viewer.html in a browser. Select a solid to highlight it in white, orbit by dragging, switch between model, overlay and scan, and edit centre or dimensions in millimetres. Export JSON saves metres. Original validation becomes invalid after editing. Editing does not constrain neighbouring parts. Save edited.json in a separate folder. To rebuild OBJ, MTL and CSV there, run the following command using the actual saved path.

~~~powershell
Set-Location D:\Github_Multi-Robot-Scan-to-BIM-VLM
.venv\Scripts\python.exe -B src/scan_bim/pump_review/solids.py "$HOME/Downloads/edited.json"
~~~

The exporter writes alongside the input JSON and replaces files of the same name. Keep assembly.obj and assembly.mtl together. Interpret OBJ units as metres and Z as up. parameters.json stores analytic solids, dimensions_mm.csv provides rounded measurements, and viewer.html embeds the initial scan and parameters.

The fitted casing measures 879.25 mm in diameter by 492.03 mm along X. The candidate drive measures 599.38 by 1112.40 mm. The apparent shaft measures 179.36 by 327.96 mm. These decimals describe fit output and do not imply instrument precision. Of 53814 cells, 16 were excluded as ambiguous. The 10758 reserved points had a 2.75 mm RMS distance and 8.66 mm 95th percentile. The drive group has the largest 95th percentile at 10.72 mm. The same point split informed model refinement, so these are internal diagnostics. Ten module tests passed including four geometry tests.

The component count and overall topology are assumed. The cylindrical parts include two stepped connections. Hidden ends and inferred support heights are approximations. The solids can overlap where they meet. No Boolean union, wall thickness, flow function, exact asset ID or certified IFC representation is implied. Next validate hidden geometry and port semantics before converting to IFC.
