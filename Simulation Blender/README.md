# Mission film and visual evidence

[Project](../README.md) · [Evidence](blender_film/evidence.json) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Follow [trajectory](blender_trajectory/), [gait](blender_walk/), [inspection overlays](blender_evidence/), [IFC visualisation](blender_bim/) and [editing](blender_film/). The edit specifies 1,152 frames. Rendering requires the lab scenes. The [final film](P01_GitHub.mp4) contains 1,152 H.264 frames at 1280 × 720 over 48 seconds (24 fps on average). The cover is a preview. Check the exported movie for camera occlusion and label timing before release.

## Reproduction

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## Modules

- [blender_bim](blender_bim/)
- [blender_evidence](blender_evidence/)
- [blender_film](blender_film/)
- [blender_forward](blender_forward/)
- [blender_go2](blender_go2/)
- [blender_hall](blender_hall/)
- [blender_lighting](blender_lighting/)
- [blender_realism](blender_realism/)
- [blender_trajectory](blender_trajectory/)
- [blender_walk](blender_walk/)
