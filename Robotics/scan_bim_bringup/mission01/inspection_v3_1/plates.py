"""Build separate Gazebo fixtures. No registry is passed to the reader."""
import struct
import zlib
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "outputs/vlm/active_perception"
FONT = {
    "P":"11110 10001 10001 11110 10000 10000 10000",
    "-":"00000 00000 00000 11111 00000 00000 00000",
    "0":"01110 10001 10001 10001 10001 10001 01110",
    "1":"00100 01100 00100 00100 00100 00100 01110",
    "2":"01110 10001 00001 00010 00100 01000 11111",
    "3":"11110 00001 00001 01110 00001 00001 11110",
    "4":"00010 00110 01010 10010 11111 00010 00010"}
YELLOW = (255, 218, 16)
BLACK = (12, 14, 17)


def png(rgb):
    def chunk(key, data):
        return struct.pack(">I",len(data))+key+data+struct.pack(">I",zlib.crc32(key+data))
    h,w,_ = rgb.shape
    data = b"".join(b"\0"+row.tobytes() for row in rgb)
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))
            + chunk(b"IDAT",zlib.compress(data))+chunk(b"IEND",b""))


def rectangles(text):
    yield 0,0,.50,.15,YELLOW
    for j,c in enumerate(text):
        for i,row in enumerate(FONT[c].split()):
            for k,bit in enumerate(row):
                if bit == "1":
                    yield (7*j+k-12.5)*.016,(3-i)*.016,.016,.016,BLACK


def fixture(text, angle=0):
    y,x = np.indices((224,640))
    rgb = np.full((224,640,3),[111,65,28],np.uint8)
    for u,v,w,h,color in rectangles(text):
        rgb[(abs((x-320)/(1100*np.cos(angle))-u)<=w/2) &
            (abs((112-y)/1100-v)<=h/2)] = color
    return png(rgb)


def build():
    source = ROOT/"industrial_environment/gazebo_world/hall_v07/hall_v07_open.sdf"
    tree = ET.parse(source)
    world = tree.find("world")
    for j in range(4):
        model = ET.SubElement(world,"model",name=f"asset_plate_{j}")
        ET.SubElement(model,"static").text = "true"
        ET.SubElement(model,"pose").text = f"{4.5+7*j} 7.493 0.08 0 0 0"
        link = ET.SubElement(model,"link",name="plate")
        for i,(x,z,w,h,color) in enumerate(rectangles(f"P-0{j+1}")):
            vis = ET.SubElement(link,"visual",name=f"block{i}")
            ET.SubElement(vis,"pose").text = f"{x} {-.005 if i else 0} {z} 0 0 0"
            box = ET.SubElement(ET.SubElement(vis,"geometry"),"box")
            ET.SubElement(box,"size").text = f"{w} {0.003 if i else 0.010} {h}"
            mat = ET.SubElement(vis,"material")
            for key in ("ambient","diffuse","emissive"):
                factor = .8 if key == "emissive" else .15
                ET.SubElement(mat,key).text = " ".join(str(factor*c/255) for c in color)+" 1"
    # Anonymous camera stations, separated from the decision process.
    for j in range(4):
        for k,dx in enumerate((-.32,.32)):
            slot = 2*j+k
            camera = ET.SubElement(world,"model",name=f"observer_{slot}")
            ET.SubElement(camera,"static").text = "true"
            yaw = np.arctan2(1.25,-dx)
            ET.SubElement(camera,"pose").text = f"{4.5+7*j+dx} 6.25 .43 0 .11 {yaw}"
            link = ET.SubElement(camera,"link",name="eye")
            sensor = ET.SubElement(link,"sensor",name="rgb",type="camera")
            ET.SubElement(sensor,"topic").text = f"/inspection/view{slot}"
            ET.SubElement(sensor,"always_on").text = "true"
            ET.SubElement(sensor,"update_rate").text = "1"
            optics = ET.SubElement(sensor,"camera")
            ET.SubElement(optics,"horizontal_fov").text = "1.25"
            resolution = ET.SubElement(optics,"image")
            ET.SubElement(resolution,"width").text = "1280"
            ET.SubElement(resolution,"height").text = "720"
            ET.SubElement(resolution,"format").text = "R8G8B8"
            clip = ET.SubElement(optics,"clip")
            ET.SubElement(clip,"near").text = ".05"
            ET.SubElement(clip,"far").text = "25"
    OUT.mkdir(parents=True,exist_ok=True)
    tree.write(OUT/"hall_v07_tagged.sdf",encoding="utf-8")


if __name__ == "__main__":
    build()
