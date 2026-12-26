"""Run the pinned offline episode in a fresh, disposable work tree."""
from pathlib import Path
import shutil, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parent

def prepare():
    build = ROOT / ".work"
    build.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=build))
    src = work / "src/scan_bim"
    shutil.copytree(ROOT/"Simulation Rviz_Gazebo/hall",src)
    for group in ("Scan-to-BIM","VLM","Evaluation","Simulation Blender","Simulation Rviz_Gazebo","Robotics"):
        for module in (ROOT/group).iterdir():
            if module.is_dir() and module.name not in ("scan_bim_bringup","hall","__pycache__"):
                shutil.copytree(module,src/module.name)
    shutil.copytree(ROOT/"Robotics/scan_bim_bringup",work/"ros2_ws/src/scan_bim_bringup")
    ref = work/"industrial_environment/reference_ifc"
    ref.mkdir(parents=True)
    shutil.copyfile(ROOT/"Simulation Rviz_Gazebo/hall_v07.ifc",ref/"hall_v07.ifc")
    return work

if __name__=="__main__":
    folder = prepare()
    print("Working folder",folder,flush=True)
    subprocess.run([sys.executable,"-B",str(folder/"src/scan_bim/integrated_bim/run.py"),
                    str(ROOT/"Robotics/onboard.zip"),"--recorded"],cwd=folder,check=True)
