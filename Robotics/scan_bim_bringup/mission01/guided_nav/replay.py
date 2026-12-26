"""Two stationary replay inputs. Velodyne horizontal slice approximates /scan."""
import csv,io,json,math,sys,zipfile
from pathlib import Path
import numpy as np
from choices import Guide, select

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/"src/scan_bim/active_perception"))
from reader import serve,api,read
sys.path.insert(0,str(HERE.parent/"go2_inspection"))
from onboard_io import locate
from plates import png
OUT=ROOT/"outputs/vlm/guided_nav"


def replay():
    OUT.mkdir(exist_ok=True,parents=True)
    guide=Guide(json.loads((HERE/"memory.json").read_bytes()))
    name="onboard_20261222_024105"
    with zipfile.ZipFile(Path.home()/"Downloads/Telegram Desktop"/(name+".zip")) as z:
        travel=list(csv.DictReader(io.StringIO(z.read(name+"/travel.csv").decode())))
        print(travel[0],flush=True)
        for label in ("preflight","scan_B"):
            stem=name+"/"+label
            image=z.read(stem+".png")
            with np.load(io.BytesIO(z.read(stem+".npz")),allow_pickle=False) as data:
                cloud=data["velodyne_points_points"]
                x,y,_=cloud[abs(cloud[:,2])<.25].T
                pose=data["velodyne_points_points_pose"]
                yaw=math.remainder(math.pi+2*math.atan2(pose[5],pose[6]),math.tau)
                p=(19.85-pose[0]-.37*math.cos(yaw),18.2-pose[1]-.37*math.sin(yaw),yaw)
                context=guide.options(p,np.hypot(x,y),np.arctan2(y,x),[])
            print(label,p,context,flush=True)
            result=select(image,context,api)
            if result["action"]=="CHECK":
                with np.load(io.BytesIO(z.read(stem+".npz")),allow_pickle=False) as data:
                    crop=locate(data)[2]
                    result["ocr"]=read(png(crop)) if crop is not None else None
            print(result,flush=True)
            (OUT/(label+".json")).write_text(json.dumps(dict(context=context,answer=result),indent=2))


if __name__=="__main__":
    serve(replay)
