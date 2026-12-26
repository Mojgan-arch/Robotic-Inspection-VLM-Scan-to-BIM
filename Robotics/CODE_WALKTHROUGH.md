# Go2 acquisition and recovery

[Project](../README.md) · [Evidence](onboard.zip) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Start with [the mission](scan_bim_bringup/mission01/) and [resume logic](scan_bim_bringup/mission01/inspection_resume/). The archive contains three captures across two sessions. B and C agreed on P-01. The gate rejects conflicting tags and checks separate images, camera displacement and pedestal consistency. Live operation requires the original ROS 2 Jazzy and Gazebo setup. Test interruption recovery in additional layouts before deployment.

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## consensus

The project defines the procedure below. It uses Python math for supporting operations.

~~~python
def consensus(rows):
    tags = {r["tag"] for r in rows if r["tag"]}
    if len(tags)>1 or tags-{"P-01"}:
        return "HUMAN_REVIEW"
    for i,a in enumerate(rows):
        for b in rows[:i]:
            if (a["tag"] == b["tag"] == "P-01" and a["sha"] != b["sha"]
                    and math.dist(a["camera"],b["camera"])>=.35
                    and math.dist(a["pedestal"],b["pedestal"])<=.30):
                return "TAG_MATCH"
    return "REINSPECT"
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Go2 acquisition and recovery | [Source](scan_bim_bringup/mission01/go2_inspection/onboard_io.py#L60-L70) | scan_bim_bringup/mission01/go2_inspection/onboard_io.py | consensus | 60–70 | Python math |

