# Mission film and visual evidence

[Project](../README.md) · [Evidence](blender_film/evidence.json) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Follow [trajectory](blender_trajectory/), [gait](blender_walk/), [inspection overlays](blender_evidence/), [IFC visualisation](blender_bim/) and [editing](blender_film/). The edit specifies 1,152 frames. Rendering requires the lab scenes. The [final film](P01_GitHub.mp4) contains 1,152 H.264 frames at 1280 × 720 over 48 seconds (24 fps on average). The cover is a preview. Check the exported movie for camera occlusion and label timing before release.

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## timeline

The project defines the procedure below. It uses Python, Blender and FFmpeg for supporting operations.

~~~python
def timeline():
    rows = []
    for camera,start,count,label in CUTS:
        for i in range(count):
            u = i/(count-1)
            rows.append((len(rows)+1,camera,start+i,label,u*u*(3-2*u)))
    return rows
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Mission film and visual evidence | [Source](blender_film/film.py#L20-L26) | blender_film/film.py | timeline | 20–26 | Python, Blender and FFmpeg |

