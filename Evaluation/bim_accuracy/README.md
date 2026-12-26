# P-01 | Scan-to-BIM accuracy evaluation

Compare the delivered IFC4 model against the simulated design without feeding equipment coordinates back into registration or fitting. The read-only inputs are industrial_environment/reference_ifc/hall_v07.ifc and outputs/scan_to_bim/pipe_reconstruction/P01_pipes.ifc. Use Python 3.10+, NumPy and IfcOpenShell (tested with 0.9.0.post1). Run from the repository root in PowerShell.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/bim_accuracy/evaluate.py
.venv/Scripts/python.exe -B src/scan_bim/bim_accuracy/test_accuracy.py
~~~

Open outputs/evaluation/bim_accuracy/index.html. The same directory contains components.csv for signed centre offsets, dimensions.csv for every scalar comparison, ports.csv for pump interfaces and metrics.json for aggregate measures, graph differences and input SHA-256 values. Running again replaces the report. Archive the current files before future revisions.

Scope | Solids | Centre RMSE (mm) | Dimensions | Dimension MAE (mm)
---|---:|---:|---:|---:
Pump | 11 | 7.738 | 26 | 4.766
Adjacent piping | 5 | 9.959 | 11 | 8.254
Combined | 16 | 8.495 | 37 | 5.803

The side and upper pump interfaces differ by 3.920 and 2.053 mm. All five internal links match. Reference flow roles are SINK and SOURCE. The reconstruction retains NOTDEFINED. This result measures geometry and undirected adjacency on a selected subset. It does not certify flow, wall thickness, unobserved lines, pointwise surface accuracy or field performance.

Review the single-view tail boundary at the elbow (+50.00 mm length), drive saddle (+39.21 mm height) and casing foot (+25.28 mm height). The two supports use inferred contact planes. Check the fitting assumption before acquiring new low oblique views. The hall shell was used during registration, so this is a same-scene comparison. Reserve fresh scenes for subsequent validation.
