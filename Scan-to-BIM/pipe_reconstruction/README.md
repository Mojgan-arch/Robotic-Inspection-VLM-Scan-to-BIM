# P-01 pipe and connection reconstruction

The local survey extends the registered hall IFC4 with outer envelopes adjoining the two reconstructed pump rims. Side and upper are candidate suction and discharge branches respectively. No instrument or drawing confirms the flow direction. IFC flow remains NOTDEFINED. This is a geometric inspection model, unsuitable for hydraulic or fabrication calculations.

Use the repository Python environment with NumPy and IfcOpenShell. Keep outputs/scan_to_bim/P01/parameters.json and global_registration/Hall_P01.ifc and transform.json under outputs/scan_to_bim. The archived continuation is also inside backup 04B. From the repository root run

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/pipe_reconstruction/pipes.py "$HOME/Downloads/Telegram Desktop/onboard (8).zip"
.venv/Scripts/python.exe -B src/scan_bim/pipe_reconstruction/test_pipes.py
~~~

Open outputs/scan_to_bim/pipe_reconstruction/P01_pipes.ifc for the updated model. sections.svg compares median observations and fitted envelopes. schedule.csv records outer diameters, sample counts, residuals and hall endpoints. profiles.json stores the axial observations and model in metres. The previous IFC remains untouched.

Branch | Length including fittings | Straight outer diameter | Evidence limits
---|---|---|---
Side | 850 mm | 297.82 mm | Straight section observed only in A. Flange P95 radial residual 13.87 mm.
Upper | 270 mm | 194.68 mm | Straight section observed in A and B. First 40.19 mm inferred across a gap.

Four offline tests passed. Five physical connections join the pump, two flanges, one transition and two straight runs. Both open ends mark survey limits. Registration uncertainty carries over. Future work needs additional views of the bend and elevated fitting and a verified flow diagram. No reference pipe coordinates were used.
