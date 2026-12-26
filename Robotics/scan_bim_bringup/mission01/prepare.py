"""Build a local, reversible CHAMP gait trial. No vendor files are changed."""
from pathlib import Path
import sys
import yaml


def configure(source, gait, destination):
    key = 'gait_config = os.path.join(unitree_go2_sim, "config/gait/gait.yaml")'
    if source.count(key) != 1:
        raise ValueError("Unexpected launch version")
    params = gait["/**"]["ros__parameters"]["gait"]
    if abs(params["swing_height"]-.04)>.0001:
        raise ValueError("Review modified CHAMP settings first")
    params["swing_height"] = .135
    source = source.replace(key, "gait_config = "+repr(str(destination / "trial.yaml")))
    compile(source,"terrain.launch.py","exec")
    (destination/"trial.yaml").write_text(yaml.safe_dump(gait))
    (destination/"terrain.launch.py").write_text(source)


if __name__ == "__main__":
    from ament_index_python.packages import get_package_share_directory
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from prepare_go2 import adapt
    pkg = Path(get_package_share_directory("unitree_go2_sim"))
    source = adapt((pkg/"launch/unitree_go2_launch.py").read_text())
    configure(source,yaml.safe_load((pkg/"config/gait/gait.yaml").read_text()),Path(sys.argv[1]))
