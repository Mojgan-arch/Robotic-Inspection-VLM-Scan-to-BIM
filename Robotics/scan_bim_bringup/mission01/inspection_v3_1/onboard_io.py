"""Onboard capture packaging and local RGB-D validation."""
import hashlib
import math
import sys
import zipfile
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
if not (HERE/"fusion.py").exists():
    sys.path.insert(0,str(HERE.parents[4]/"src/scan_bim/pump_review"))
import fusion
from review import project

STATIONS = ("scan_A","scan_B","scan_C")


def bundle(dest):
    path = dest/"onboard.zip"
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        for p in sorted(dest.iterdir()):
            if p.suffix in (".png",".npz",".log",".csv",".json",".html"):
                z.write(p,p.name)
    print("Transfer",path)


def locate(a):
    if (str(a["rgb_topic"]) != "/d455/image" or str(a["d455_image_encoding"]) != "rgb8"
            or str(a["d455_image_frame"]) != "d455_camera_link"
            or a["d455_points_frame"] != a["d455_image_frame"]
            or a["d455_points_stamp_ns"] != a["d455_image_stamp_ns"] or np.any(a["D"])
            or list(a["d455_image_layout"][:3]) != [480,640,1920]):
        raise ValueError("Invalid D455 association")
    image = a["d455_image"].reshape(480,640,3)
    xyz = a["d455_points"].astype(float)
    uv = project(xyz,a["K"])
    r,g,b = image[uv[:,1],uv[:,0]].T.astype(float)
    pose = a["d455_points_pose"]
    x,y,z,w = pose[3:]
    skew = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    world = xyz@(np.eye(3)+2*w*skew+2*skew@skew).T+pose[:3]
    brown = (g>.51*r)&(r>1.3*g)&(g>1.15*b)&(b>.22*g)&(xyz[:,0]<3.6)
    if brown.sum()<500:
        raise ValueError("Insufficient pedestal evidence")
    aligned,R,t = fusion.align(world[brown])
    u,v,h = (world@R.T-t).T
    # Search only a yellow patch attached to the near face of this pedestal.
    mask = (abs(u)<.32)&(abs(v)<.055)&(h<.02)&(h>-.19)&(r>140)&(g>120)&(b<100)
    crop = None
    if mask.sum() >= 160:
        l,top = uv[mask].min(0)
        right,bottom = uv[mask].max(0)+1
        width,height = right-l,bottom-top
        if (width>=40 and height>=12 and 1.3<width/height<5 and mask.sum()>.28*width*height
                and l>=4 and top>=4 and right<=636 and bottom<=476):
            crop = image[top-4:bottom+4,l-4:right+4].repeat(4,0).repeat(4,1)
    return image, aligned, crop, t@R, pose[:3]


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
