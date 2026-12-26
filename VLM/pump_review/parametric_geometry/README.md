# Parametric geometry reconstruction – Readme

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../README.md).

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
