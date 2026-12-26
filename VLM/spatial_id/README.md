# Spatial asset identification | Hall v07

This offline evaluator asks which pump best explains the frozen three-view bypass observation. It compares all four IFC tags before checking the requested P-01 target. The IFC generated the simulated environment and belongs exclusively to post-run evaluation. Keep results out of spatial memory, prompts and control.

## Reproduction

Use the repository Python environment with NumPy and IfcOpenShell. Retain the verification module and its region file, pump_review, mission01 RGB files, inspection and spatial memory JSON, and industrial_environment/reference_ifc/hall_v07.ifc. The default archive is ~/Downloads/Telegram Desktop/bypass_20261221_015443.zip. Supply --archive PATH if relocated.

```powershell
.\.venv\Scripts\python.exe -B src/scan_bim/spatial_id/identify.py
.\.venv\Scripts\python.exe -B -m unittest discover -s src/scan_bim/spatial_id
```

Open outputs/evaluation/spatial_id/index.html after successful execution. result.json records the reference digest, observation binding, candidate distances, geometry fractions and separate review gates. A failed run can leave an older report on disk.

## Findings and scope

P-01 won all views at 0.336, 0.346 and 0.377 m. The smallest competing distance was 7.303 m. The largest deviation from the coordinate median was 0.036 m. All six groups passed the local geometry screen in all views. Six tests passed. These are conditional simulation results on one episode. The green simulation check covers identity and observed geometry only. Existing verification still requires independent identity evidence and six component approvals. No return trajectory, equipment health or human acceptance is certified.

A shared registration bias can defeat agreement across views. The repeated assets have similar shapes. Next use surveyed landmarks and a separately maintained asset register, evaluate more episodes and obtain documented review through the verification evidence workflow.
