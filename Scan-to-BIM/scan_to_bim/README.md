# P-01 | From onboard RGB-D to IFC4

This local reconstruction preserves the link between the resumed inspection and the resulting asset. Use Python with NumPy and IfcOpenShell (tested with 0.9.0.post1). From the repository root in PowerShell run

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/scan_to_bim/export.py "$HOME/Downloads/Telegram Desktop/onboard (8).zip"
~~~

The same input is in backup 04B under lab/onboard (8).zip. The exact archive hash is required. No ROS runtime, reference IFC or model server is used. Each run replaces the local P01 export.

Open outputs/scan_to_bim/P01/viewer.html in a browser to compare fitted solids to fused observations. Browser edits do not update IFC. Use P01.ifc for exchange, dimensions_mm.csv for dimensions, parameters.json for residuals and assembly.obj with assembly.mtl for a mesh preview.

The round trip passed schema checks and six component bounding-box comparisons. The IfcPump decomposes into six named proxies containing eleven swept solids. Of 49,260 fused cells, seven ambiguous cells were excluded. On 9,848 withheld centroids the median surface residual was 0.259 mm and P95 was 2.339 mm.

This is a resumed Gazebo capture. The pedestal defines the local origin. Spatial containers organize the asset without reconstructing the building. Color, orientation and shape priors are scene-specific. The shaft remains a candidate. Next register the local frame with independent hall control points and evaluate unseen views before modeling connected piping.
