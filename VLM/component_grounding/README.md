# Component-level visual grounding and verification

The previous full-frame assessment proposed completion while reporting unclear components. This offline stage rechecks that coverage issue with localized evidence. Identity remains the responsibility of robust_identity. Navigation, physical condition, operation and engineering approval are outside scope.

## Replay on the laptop

From the repository root in PowerShell, using the existing project environment and NumPy:

~~~powershell
$g = 'src/scan_bim/component_grounding'
.venv/Scripts/python.exe -B "$g/verify_parts.py"
.venv/Scripts/python.exe -B "$g/test_release.py"
~~~

The two onboard archives are the 214855 V3.1 ZIP under outputs/robotics/unitree_go2 and the 024105 ZIP in the Telegram Desktop downloads folder. See MISSION in robust_identity/collect_blind.py and DEFAULT in integrated_vlm/pipeline.py. Each archive requires matching integrated_vlm/report.json and robust_identity/decision.json in its digest directory under outputs/vlm, plus saved relations.json and close.json in outputs/vlm/component_grounding/<digest>.

Run relations.py and then closeup.py before replay to regenerate the two sets of model measurements. The existing active_perception adapter starts local Ollama with qwen3-vl:4b. Regeneration replaces measurements incrementally. Archive old files first. An incomplete collection cannot be replayed as complete. The optional probe.py reproduces the initial crop experiment on 214855 only. It writes measurements.json and crop previews, excluded from release.

Each digest directory receives verification.json and a portable Persian inspection.html. The pink overlay marks geometry-selected pixels. The two displayed labels are separate seeds on the same image. Full input questions and raw responses remain in relations.json. Older reports are preserved.

## Assumptions

Both runs show a simulated assembly with the same layout. The fixed orientation, material mask and geometric descriptions provide strong priors. This is assisted classification with correlated data. No evaluation truth or station-specific answer is sent to the model. The colored overlay obscures texture, so this cannot diagnose defects. Validate on new layouts and compare RGB-only and geometry-only controls before generalizing.


## Measured replay

Each mission had 17 eligible view/part combinations. Two seeds per protocol and two protocols produced 136 model calls across both missions, excluding the 34-call exploratory probe. Nine release tests passed. Each row counts components with qualifying pairs.

Mission | Full plus bounds | Close-up | Both | Union with geometry | Coverage decision
---|---|---|---|---|---
214855 | 4 | 3 | 1 | 6 | COMPLETE
024105 | 5 | 3 | 2 | 6 | COMPLETE

The prior REINSPECT remains in the source records. The new decision applies to simulated visual coverage using the union rule developed on these recordings. Both reports have cross_protocol_agreement false. The casing and side inlet in 214855 depend on close-ups, while the drive, spindle and upper outlet depend on full scenes. Neither run would pass a requirement for agreement of both methods on all parts. Future tests should freeze the rule and vary orientation, occlusion and equipment.
