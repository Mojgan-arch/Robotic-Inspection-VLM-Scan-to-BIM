"""Export a standalone reference viewer and an anonymous static Gazebo world."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import ifcopenshell as ifc
import ifcopenshell.geom
import numpy as np
from .access import read_bounds, routes_for, flight_path, audit, flight_audit


def meshes(path):
    """Read per-product triangles in IFC world metres and display colours."""
    model = ifc.open(str(path))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    parts = []
    for obj in model.by_type("IfcElement"):
        shape = ifcopenshell.geom.create_shape(settings, obj)
        points = np.array(shape.geometry.verts).reshape(-1,3)
        faces = np.array(shape.geometry.faces).reshape(-1,3)
        rgb = shape.geometry.materials[0].diffuse
        if not np.isfinite(points).all() or faces.min()<0 or faces.max()>=len(points):
            raise ValueError(obj.Name)
        group = "Plant"
        if obj.is_a() in ("IfcWall","IfcRoof") or obj.Name.startswith(("Joist-", "Girder-", "Column-")):
            group = "Shell"
        elif obj.Name.startswith(("Deck-", "Half-", "Go2-", "Test-", "Ramp-", "Rail-", "Stair-")):
            group = "Terrain"
        parts.append([group, obj.Name, [rgb.r(),rgb.g(),rgb.b()], points.round(6).tolist(), faces.tolist()])
    return parts


def world(parts, destination):
    """Group geometry by appearance. Omit semantic names, IDs and trajectories."""
    root = ET.Element("sdf", version="1.9")
    scene = ET.SubElement(root,"world",name="pump_hall")
    def tag(parent, key, value):
        ET.SubElement(parent,key).text = value
    for filename, name in (("physics","Physics"),("user-commands","UserCommands"),
                           ("scene-broadcaster","SceneBroadcaster"),("sensors","Sensors"),
                           ("imu","Imu"),("magnetometer","Magnetometer"),("air-pressure","AirPressure")):
        plugin = ET.SubElement(scene,"plugin",filename="gz-sim-"+filename+"-system",name="gz::sim::systems::"+name)
        if name == "Sensors":
            tag(plugin,"render_engine","ogre2")
    lights = ET.SubElement(scene,"scene")
    tag(lights,"ambient","0.42 0.42 0.42 1")
    tag(lights,"background","0.18 0.23 0.28 1")
    for i,x in enumerate((5,15,25)):
        light = ET.SubElement(scene,"light",name=f"lamp{i}",type="point")
        tag(light,"pose",f"{x} 10 7.7 0 0 0")
        tag(light,"diffuse","0.85 0.87 0.9 1")
        att = ET.SubElement(light,"attenuation")
        for key,val in (("range","24"),("constant","1"),("linear","0.07"),("quadratic","0.018")):
            tag(att,key,val)
    model = ET.SubElement(scene,"model",name="building")
    tag(model,"static","true")
    link = ET.SubElement(model,"link",name="structure")
    groups = defaultdict(list)
    for group,name,rgb,vertices,faces in parts:
        hidden = group == "Shell"
        if name == "Floor":
            rgb = [.48,.52,.56]
        groups[tuple(rgb),hidden].append((vertices,faces))
    omit = []
    with ZipFile(destination,"x",compression=ZIP_DEFLATED) as archive:
        for index,((rgb,hidden),items) in enumerate(groups.items()):
            uri = f"meshes/part{index:02}.obj"
            color = " ".join(map(str,rgb))
            mtl = f"part{index:02}.mtl"
            archive.writestr("meshes/"+mtl, f"newmtl finish{index}\nKa {color}\nKd {color}\nKs 0.04 0.04 0.04\nNs 8\nd 1\nillum 2\n")
            rows, offset, normal = [f"mtllib {mtl}",f"o part{index:02}",f"usemtl finish{index}"], 1, 1
            for vertices,faces in items:
                rows.extend(f"v {x} {y} {z}" for x,y,z in vertices)
                triangles = np.asarray(vertices)[faces]
                normals = np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
                lengths = np.linalg.norm(normals,axis=1)
                if np.any(lengths == 0):
                    raise ValueError(f"Degenerate triangle in {uri}")
                for (a,b,c),(x,y,z) in zip(faces,normals/lengths[:,None]):
                    rows.append(f"vn {x:.8g} {y:.8g} {z:.8g}")
                    rows.append(f"f {a+offset}//{normal} {b+offset}//{normal} {c+offset}//{normal}")
                    normal += 1
                offset += len(vertices)
            archive.writestr(uri,"\n".join(rows)+"\n")
            for role in ("visual","collision"):
                node = ET.SubElement(link,role,name=role+str(index))
                tag(ET.SubElement(ET.SubElement(node,"geometry"),"mesh"),"uri",uri)
                if role=="visual":
                    if hidden:
                        omit.append(node)
                    mat = ET.SubElement(node,"material")
                    for channel in ("ambient","diffuse"):
                        tag(mat,channel," ".join(map(str,(*rgb,1))))
        ET.indent(root)
        archive.writestr("hall_v07.sdf", ET.tostring(root, encoding="utf-8"))
        for visual in omit:
            link.remove(visual)
        scene.set("name","pump_hall_preview")
        archive.writestr("hall_v07_preview.sdf", ET.tostring(root, encoding="utf-8"))


def publish(path, folder):
    """Create review artifacts without replacing previous exports."""
    parts, bounds = meshes(path), read_bounds(path)
    audit(bounds)
    flight_audit(bounds)
    folder.mkdir(parents=True,exist_ok=True)
    world(parts,folder/"hall_v07_gazebo.zip")
    data = {"parts":parts, "routes":routes_for(bounds), "flight":flight_path()}
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    with (folder/"hall_v07_viewer.html").open("x", encoding="utf-8") as viewer:
        viewer.write(template.replace("/*DATA*/",json.dumps(data,separators=(",",":")).replace("<","\\u003c")))
    print(len(parts),"products,",sum(len(item[4]) for item in parts),"triangles")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("folder",type=Path)
    args = parser.parse_args()
    publish(args.source,args.folder)
