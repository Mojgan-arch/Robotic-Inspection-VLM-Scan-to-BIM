# Offline VLM evidence validation

The archived model described a plate in all three views. OCR supports B and C only. This stage builds a separate evidence-based summary and preserves the original response. It neither controls the robot nor changes the live controller.

From the repository root use the existing Python environment with NumPy and run

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/vlm_validation/validate.py
~~~

Inputs are ~/Downloads/Telegram Desktop/onboard_20261222_024105.zip, outputs/vlm/robust_validation/validation.json and one recorded all_views.json under outputs/vlm/active_perception. The archive digest selects matching geometry results. Outputs are outputs/vlm/vlm_validation/REPORT.md and report.json.

The archived review supports six groups and two P-01 readings. Its visual coverage verdict is COMPLETE. All 23 checks matched expectations, comprising one baseline and 22 controlled evidence changes. Four stationary pairs agreed internally and remain separate. This replay reuses predictions. It cannot measure new-image accuracy or establish the cause of the later fall. Next collect independently labeled images with occlusions and missing plates, then measure false acceptance and abstention on unseen scenes.
