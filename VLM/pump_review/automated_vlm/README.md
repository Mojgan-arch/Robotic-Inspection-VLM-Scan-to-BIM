# Automated VLM inspection – Readme

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../README.md).

## Automated local inspection

Run from the Windows repository root with the original 640 by 480 pixel PNGs in outputs/vlm/mission01. The Python standard library manages a temporary loopback Ollama process at port 11542. The portable runtime and downloaded qwen3-vl:4b model are under weights/pump_vlm. VLM_HOME may override this directory. No lab session is required.

~~~powershell
Set-Location D:\Github_Multi-Robot-Scan-to-BIM-VLM
.venv\Scripts\python.exe -B src\scan_bim\pump_review\test_local.py
.venv\Scripts\python.exe -B src\scan_bim\pump_review\automated.py
~~~

Open outputs/vlm/mission01/qwen3_vl/report.html. Each run replaces the three raw responses, detections.json and the self-contained HTML. The report embeds the original images. The separate automated directory records an exploratory qwen3.5:4b run with a prompt naming pump and motor. Its three pump answers were prompted and do not measure blind recognition. A visual check found an incorrect top motor description in A. The final qwen3-vl prompt omits both categories and receives one anonymous image per call. Neither method reads the manual regions, IFC, telemetry or evaluation truth.

Run 20261221_015443 produced pump-family labels in three views and 5, 4 and 7 proposals. These are repeated observations. The C shaft and base are plausible. The A body box includes adjacent equipment. The B top coupling and C motor pipe are questionable. Flow direction, exact pump type, valve function and identifier remain unverified. The first 1200-token attempts gave empty output. The completed run used 6144 output tokens as an upper limit. Next validate geometry before BIM use.


