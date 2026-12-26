"""Independent simulator evaluation. Never imported by the motion controller."""
import re
import subprocess
import time
from pathlib import Path


def pose(output):
    line = output.split("RPY (rad) ]:",1)[-1]
    result = re.search(r"\[\s*([-0-9.eE+]+)\s+([-0-9.eE+]+)\s+([-0-9.eE+]+)\s*\]", line)
    return tuple(map(float,result.groups())) if result else None


def main():
    directory = Path.cwd().parent/"outputs/evaluation/mission01"
    directory.mkdir(parents=True,exist_ok=True)
    file = directory/time.strftime("truth_%Y%m%d_%H%M%S.csv")
    print("Independent evaluation:",file)
    baseline = None
    with file.open("x",buffering=1) as stream:
        stream.write("wall_time,x,y,z\n")
        while True:
            try:
                raw = subprocess.run(["gz","model","-m","go2","--pose"],capture_output=True,
                                     timeout=7,text=True)
                p = pose(raw.stdout)
                if p is None:
                    print("Missing go2 pose")
                else:
                    if baseline is None:
                        baseline = p[2]
                    stream.write(f"{time.time()},{p[0]},{p[1]},{p[2]}\n")
                    print("XYZ",p,"height change (m)",round(p[2]-baseline,3))
                time.sleep(.6)
            except subprocess.TimeoutExpired:
                print("Pose query timed out")
            except KeyboardInterrupt:
                break


if __name__=="__main__":
    main()
