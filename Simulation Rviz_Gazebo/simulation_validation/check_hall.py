"""Run on the Ubuntu simulator only. Standard library plus the Gazebo Sim CLI."""
import math
import os
from pathlib import Path
import re
import signal
import subprocess as sp
import sys
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET

RADIUS = .05
# name, surface point (m). Directions point from the room towards the surface.
CASES = [
    ((0,0,-1), {"floor": (14,10,0), "deck": (9,15,4), "landing": (18,13,.60),
                "step": (19.8,15.14,.10), "obstacle": (21.6,16.6,.05)}),
    ((0,0,1), {"roof": (14,9,8.85)}),
    ((-1,0,0), {"west": (.2,10,3)}),
    ((1,0,0), {"east": (29.8,10,3)}),
    ((0,-1,0), {"south": (14,.2,3)}),
    ((0,1,0), {"north": (14,19.8,3)}),
    ((0,-.2,-1), {"ramp": (17.95,15.2,.30)}),
]


def shift(point, direction, distance):
    return tuple(x+d*distance for x,d in zip(point,direction))


def prepare(source, direction, targets):
    root = ET.parse(source).getroot()
    world = root.find("world")
    if world.get("name") != "pump_hall" or len(world.findall(".//collision")) != 21:
        raise ValueError("Expected the full corrected hall_v07.sdf with 21 collisions")
    for uri in world.findall(".//mesh/uri"):
        mesh = (source.parent/uri.text).resolve()
        if not mesh.is_file():
            raise FileNotFoundError(mesh)
        uri.text = str(mesh)
    unit = tuple(v/math.hypot(*direction) for v in direction)
    gravity = world.find("gravity")
    if gravity is None:
        gravity = ET.SubElement(world,"gravity")
    gravity.text = " ".join(str(c*9.81) for c in unit)
    starts = {key:shift(pt,unit,-.55) for key,pt in targets.items()}
    starts["control"] = (42.,36.,22.)
    for key, xyz in starts.items():
        model = ET.SubElement(world,"model",name="probe_"+key)
        ET.SubElement(model,"pose").text = " ".join(map(str,xyz))+" 0 0 0"
        link = ET.SubElement(model,"link",name="body")
        mass = ET.SubElement(link,"inertial")
        ET.SubElement(mass,"mass").text = "1"
        inertia = ET.SubElement(mass,"inertia")
        for axis in ("ixx","iyy","izz"):
            ET.SubElement(inertia,axis).text = str(.4*RADIUS**2)
        collision = ET.SubElement(link,"collision",name="ball")
        sphere = ET.SubElement(ET.SubElement(collision,"geometry"),"sphere")
        ET.SubElement(sphere,"radius").text = str(RADIUS)
    return ET.ElementTree(root), starts, unit


def pose(key, env):
    result = sp.run(["gz","model","-m","probe_"+key,"--pose"],env=env,
                    capture_output=True,text=True,timeout=12)
    number = r"([-+0-9.eE]+)"
    match = re.search(r"\[\s*"+r"(?:\s*\|\s*|\s+)".join([number]*3)+r"\s*\]", result.stdout)
    if not match:
        raise RuntimeError("Pose unavailable: "+(result.stdout+result.stderr)[-600:])
    return tuple(map(float,match.groups()))


def run_case(source, direction, targets, folder):
    tree, starts, unit = prepare(source,direction,targets)
    temp = folder/"probe.sdf"
    tree.write(temp,encoding="utf-8")
    env = dict(os.environ,GZ_PARTITION="probe_"+uuid.uuid4().hex,LC_ALL="C")
    log = folder/"server.log"
    with log.open("w") as stream:
        server = sp.Popen(["gz","sim","-s","-r",str(temp)],env=env,stdout=stream,
                          stderr=sp.STDOUT,start_new_session=True)
        try:
            deadline = time.monotonic()+70
            while True:
                time.sleep(1)
                if server.poll() is not None or time.monotonic()>deadline:
                    raise RuntimeError("Server stopped or control did not move. "+log.read_text(errors="replace")[-800:])
                try:
                    free = pose("control",env)
                except (RuntimeError,sp.TimeoutExpired) as error:
                    if time.monotonic() > deadline:
                        raise
                    print("Waiting for Gazebo:",error,flush=True)
                    continue
                travel = sum((x-y)*d for x,y,d in zip(free,starts["control"],unit))
                if travel > 4:
                    break
            print("Free travel %.2f m" % travel,flush=True)
            samples = [{key:pose(key,env) for key in targets} for _ in range(2)]
            ok = True
            for key, surface in targets.items():
                target = shift(surface,unit,-RADIUS)
                errors = [math.dist(frame[key],target) for frame in samples]
                passed = max(errors)<=.02 and math.dist(samples[0][key],samples[1][key])<=.005
                print("PASS" if passed else "FAIL",key,"XYZ",samples[1][key],
                      "max error %.4f m" % max(errors),flush=True)
                ok &= passed
            return ok
        finally:
            if server.poll() is None:
                os.killpg(server.pid,signal.SIGINT)
                try:
                    server.wait(timeout=10)
                except sp.TimeoutExpired:
                    os.killpg(server.pid,signal.SIGKILL)
                    server.wait()


def main():
    source = Path("hall_v07.sdf").resolve(strict=True)
    sp.run(["gz","sdf","-k",str(source)],check=True)
    with tempfile.TemporaryDirectory() as tmp:
        results = [run_case(source,d,t,Path(tmp)) for d,t in CASES]
    print("ALL PROBES PASSED" if all(results) else "COLLISION CHECK FAILED")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
