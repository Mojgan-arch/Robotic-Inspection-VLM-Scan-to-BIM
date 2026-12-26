"""Build the portable Gazebo-only launch and review bundle."""
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = ROOT/"outputs/vlm/active_perception"


def build():
    scene = ET.parse(OUT/"hall_v07_tagged.sdf").getroot()
    world = scene.find("world")
    for model in world.findall("model"):
        if model.get("name").startswith("observer_"):
            world.remove(model)
    if scene.findall(".//sensor") or len(world.findall("model")) != 5:
        raise ValueError("Unexpected world")
    files = [HERE/name for name in ("mission.sh","onboard.py","onboard_io.py","robust.py","README.md",
                                      "CODE_WALKTHROUGH.md","MATH_EXPLANATION.md")]
    files += [HERE.parent/name for name in ("bypass.py","bypass.rviz","route.py","inspect_stop.py")]
    files += [ROOT/"src/scan_bim/active_perception"/name for name in ("reader.py","plates.py")]
    files += [ROOT/"src/scan_bim/pump_review"/name for name in ("fusion.py","review.py","automated.py")]
    path = OUT/"go2_inspection_robust.zip"
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("go2_inspection/onboard.sdf",ET.tostring(scene))
        for p in files:
            z.writestr("go2_inspection/"+p.name,p.read_bytes().replace(b"\r\n",b"\n"))
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
    print(path)


if __name__=="__main__":
    build()
