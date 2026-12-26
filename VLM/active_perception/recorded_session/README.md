# Recorded plate verification – Readme

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../README.md).

## Gazebo recording and all-view decision

The laptop run now accepts the eight RGB arrays in plate_views_1797901918708545159.npz. The fixed observer links contain camera sensors without visual meshes. Their physical housings are invisible in the scene. The rendered images are available in the report.

```powershell
$stage = "src/scan_bim/active_perception"
.\.venv\Scripts\python.exe -B "$stage/session_review.py" "$HOME/Downloads/Telegram Desktop/plate_views_1797901918708545159.npz"
```

This uses the existing local runtime plus the archived mission_decision inputs. No ROS process is required on the laptop. Inspect outputs/vlm/active_perception/618b696093a61c649ba0b12f4673c9672867d25707453b2f527222800e774115/index.html after successful execution. candidate.json records adaptive selection, all_views.json contains all eight reads and decision.json captures the separate mission inference. Keep the eight view PNGs with the HTML.

The first recorded Gazebo run yielded four agreeing pairs in order P-01, P-02, P-03 and P-04. All eight 1280 by 720 images had distinct pixel hashes. The eight local calls took 79.625 s in total including initial loading. These results supersede the earlier pending camera test for this scene. The original Go2 episode has no visible plate. This later recording is evidence for the tagged scene and cannot independently certify the older episode. Next test occlusion and document scene continuity before seeking sign-off.

The model proposed HUMAN_REVIEW and the policy retained it (136.18 s). All pair readings agreed. The remaining gap is historical association, not a disagreement between observed tag strings. Six component approvals remain pending.
