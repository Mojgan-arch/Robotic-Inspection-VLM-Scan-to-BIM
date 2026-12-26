from pathlib import Path
import json
import math
import zipfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = ROOT/"outputs/vlm/inspection_v3"


def build():
    OUT.mkdir(exist_ok=True,parents=True)
    old = json.loads((ROOT/"outputs/vlm/spatial_memory/memory.json").read_bytes())
    trail = []
    for _,x,y,_ in old["track"]:
        if not trail or math.dist(trail[-1],(x,y))>.2:
            trail.append([round(x,3),round(y,3)])
    memory = dict(source=old["run"],trail=trail,candidate=old["landmarks"][0]["median_m"][:2])
    (HERE/"memory.json").write_text(json.dumps(memory))
    src = ROOT/"src/scan_bim"
    files = [HERE/name for name in ("guided.sh","retry_check.py","assessment.py","pilot.py","bypass.py","memory.json")]
    files += [HERE/k for k in ("README.md","CODE_WALKTHROUGH.md","MATH_EXPLANATION.md")]
    files += [HERE.parent/k for k in ("route.py","bypass.rviz","inspect_stop.py","go2_inspection/onboard_io.py","go2_inspection/onboard.py","go2_inspection/robust.py")]
    files += [src/"active_perception"/k for k in ("reader.py","plates.py")]
    files += [src/"pump_review"/k for k in ("fusion.py","review.py","automated.py")]
    scene = ET.parse(ROOT/"outputs/vlm/active_perception/hall_v07_tagged.sdf").getroot()
    world = scene.find("world")
    for item in world.findall("model"):
        if item.get("name").startswith("observer_"):
            world.remove(item)
    if scene.findall(".//sensor") or len(world.findall("model"))!=5:
        raise ValueError("Check tagged world")
    path = OUT/"inspection_v3_1.zip"
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("inspection_v3_1/guided.sdf",ET.tostring(scene))
        for name in ("choices.py","README.md","MATH_EXPLANATION.md","CODE_WALKTHROUGH.md"):
            z.writestr("inspection_v3_1/navigation/"+name,(HERE/"navigation"/name).read_bytes().replace(b"\r\n",b"\n"))
        for p in files:
            z.writestr("inspection_v3_1/"+p.name,p.read_bytes().replace(b"\r\n",b"\n"))
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
    print(path)


if __name__=="__main__":
    build()
