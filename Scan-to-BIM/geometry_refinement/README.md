# P-01 geometry refinement

Replace two inferred support contacts with observed front edges and locate the side elbow tangent. Run from the repository root using the existing Python 3.10+ environment, NumPy and IfcOpenShell. Keep the P01, global_registration and pipe_reconstruction outputs in place. The pinned continuation is also in backup 04B.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/geometry_refinement/test_refine.py
.venv/Scripts/python.exe -B src/scan_bim/geometry_refinement/refine.py "$HOME/Downloads/Telegram Desktop/onboard (8).zip"
.venv/Scripts/python.exe -B src/scan_bim/geometry_refinement/audit.py
~~~

Reconstruction reads RGB-D, local dimensions, registration and the delivered pipe IFC. It writes P01_refined.ifc, fit.json, sections.svg and schedule.csv under outputs/scan_to_bim/geometry_refinement. The independent audit process reads the v07 reference only after reconstruction. Open outputs/evaluation/geometry_refinement/index.html for comparisons. Reruns replace only these stage outputs.

Measurement | Original absolute error (mm) | Refined absolute error (mm)
---|---:|---:
Side straight length | 50.000 | 4.560
Drive saddle height | 39.212 | 0.197
Casing foot height | 25.283 | 0.062

Across 37 dimensions MAE decreased from 5.803 to 2.839 mm. Centre RMSE over 16 solids decreased from 8.495 to 3.110 mm. Five internal links and both pump interfaces were preserved. The largest remaining dimension error is the casing foot width (14.352 mm).

This is a development comparison on the same simulated episode that motivated the changes. Three views support the heights but only A observes the straight run. Small residuals do not imply submillimetre measurement capability. An independent oblique view of the bend and support sides would test transferability. No hydraulic properties or downstream geometry were inferred.
