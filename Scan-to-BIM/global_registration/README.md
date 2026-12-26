# Global BIM registration | P-01

Place the reconstructed pump in the engineering frame of hall v07. The input IFC stays local. The new IFC4 includes the measured assembly, four rectangular wall envelopes and floor only. Other assets, pipes and reference pump geometry are excluded. This is a local building coordinate system without a geographic CRS.

Use Python, NumPy and IfcOpenShell 0.9.0.post1. Keep outputs/scan_to_bim/P01/P01.ifc and industrial_environment/reference_ifc/hall_v07.ifc in place. From the project root run

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/global_registration/test_register.py
.venv/Scripts/python.exe -B src/scan_bim/global_registration/register.py "$HOME/Downloads/Telegram Desktop/onboard (8).zip"
.venv/Scripts/python.exe -B src/scan_bim/global_registration/plan.py
~~~

Open outputs/scan_to_bim/global_registration/plan.svg for the footprint, Hall_P01.ifc for the model and transform.json for the matrix. The archive digest pins this continuation. No lab session or VLM inference is required.

The front top midpoint of the pedestal maps to (4.49941, 7.50264, 0.16007) m with yaw +0.01052 degrees. All six part centres passed the 1 mm serialization tolerance. Three synthetic tests passed. The east band contains 564 returns with median absolute residual 17.18 mm and P95 376.18 mm. The median gate passed but the tail is large. The band includes possible non-wall surfaces. Treat this as a provisional placement. Check independent control points and investigate the tail before relying on pipe interfaces.
