# Asset identification and inspection verification

This laptop-only audit distinguishes visual support, asset identity and signed-off inspection. It preserves the automated baseline. It consumes no evaluation truth and sends no commands to ROS. It requires the project Python environment with NumPy, the sibling pump_review module and the existing spatial memory, inspection and mission01 images.

From the repository root in PowerShell run

```powershell
.\.venv\Scripts\python.exe -B src/scan_bim/verification/verify.py
.\.venv\Scripts\python.exe -B -m unittest discover -s src/scan_bim/verification
```

The archive defaults to ~/Downloads/Telegram Desktop/bypass_20261221_015443.zip. Use --archive PATH for another location of that capture. Open outputs/vlm/verification/index.html beside audit.json. Keep the adjacent mission01 images accessible. Only use the report after a successful run. Failed validation leaves prior output in place.

## Observations

For bypass_20261221_015443 the original inspection supported 3/6 classes. The assistant reviewed the three RGB views and marked 17 visible regions in regions.json before scoring. The drive housing, shaft or coupling and side connector gained support, yielding 6/6 in this assisted audit. View A lacks a clear shaft boundary. All 17 scored regions contain all corresponding selected points. Broad rectangles, shared images, color filtering and a known assembly layout limit that result. It cannot establish detection accuracy, function, fault status or equipment number. No legible asset ID was found. Six independent component approvals remain outstanding. Identity and completion remain open. Eight fixture tests passed.

## Evidence workflow

An authorized reviewer should inspect each expanded region, record visible features and limitations and supply a readable tag with scene continuity or an independently registered inventory record uniquely linking this assembly to Pump 01. A target name or proximity alone is insufficient. Prefer an existing registered record before requesting another capture.

Use --evidence DIRECTORY or outputs/vlm/verification/evidence. Place proof files there and create reviews.json as a JSON list. Each record requires the fields below. The example is deliberately incomplete.

```json
[{"episode":"bypass_20261221_015443","binding":"COPY FROM audit.json","asset":"Pump 01",
"kind":"registered_inventory","reviewer":"","association":"","file":"inventory.pdf",
"sha256":"SHA256 OF PROOF IN LOWERCASE","approved":false}]
```

Use readable_tag for a tag review. Add one component_review per class with a part field matching the audit key. Explain association in each record. Compute hashes using Get-FileHash. Approval is a reviewer decision. The program checks binding and conflicting claims. It cannot authenticate the reviewer or interpret inventory documents. Keep evidence separate from training and planning. Next validate on independently labeled scenes and add authenticated inventory integration.
