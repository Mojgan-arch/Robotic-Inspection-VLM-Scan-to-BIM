"""Import the verified inspection scene into a fresh background Blender process."""
from pathlib import Path
import math, json, zipfile, hashlib, sys, tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
DIGEST = "9fbdd93cccec5caed8afd350c00e849472d8220c673d4ec10cef96e60afb886b"
SDF = "ros2_ws/src/scan_bim_bringup/mission01/inspection_v3_1/guided.sdf"
HALL = "industrial_environment/gazebo_world/hall_v07/"

def pose(node):
    x,y,z,r,p,h = map(float,node.findtext("pose","0 0 0 0 0 0").split())
    if r or p or h or node.find("pose[@relative_to]") is not None:
        raise ValueError("Only unrotated parent-relative poses supported")
    return x,y,z

def geometry(v, archive):
    uri = v.findtext("geometry/mesh/uri")
    if uri:
        vertices, faces = [], []
        for line in archive.read(HALL+uri).decode().splitlines():
            if line.startswith("v "):
                vertices.append(tuple(map(float,line.split()[1:])))
            if line.startswith("f "):
                faces.append(tuple(int(t.split("/")[0])-1 for t in line.split()[1:]))
        return uri,vertices,faces
    a,b,c = (float(x)/2 for x in v.findtext("geometry/box/size").split())
    vertices = [(x,y,z) for z in (-c,c) for y in (-b,b) for x in (-a,a)]
    faces = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    return v.get("name"),vertices,faces

def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Unexpected lab archive")
    rows = []
    with zipfile.ZipFile(path) as archive:
        world = ET.fromstring(archive.read(SDF)).find("world")
        for model in world.findall("model"):
            for link in model.findall("link"):
                for v in link.findall("visual"):
                    name,verts,faces = geometry(v,archive)
                    offset = tuple(map(sum,zip(pose(model),pose(link),pose(v))))
                    points = [tuple(a+b for a,b in zip(pt,offset)) for pt in verts]
                    if not points or not faces or any(len(pt)!=3 or not all(map(math.isfinite,pt)) for pt in points):
                        raise ValueError(name)
                    if any(len(set(f))<3 or min(f)<0 or max(f)>=len(points) for f in faces):
                        raise ValueError(name)
                    color = tuple(map(float,v.findtext("material/diffuse").split()))
                    glow = tuple(map(float,v.findtext("material/emissive","0 0 0 1").split()))
                    rows.append((model.get("name"),Path(name).stem,points,faces,color,glow))
    if len(rows)!=221 or sum(row[0]=="building" for row in rows)!=20:
        raise ValueError("Unexpected visual count")
    return rows,world.findall("light")

def summary(rows):
    axes = list(zip(*(p for row in rows for p in row[2])))
    return dict(visuals=len(rows), vertices=len(axes[0]), faces=sum(len(r[3]) for r in rows),
                bounds_m=[[min(axis),max(axis)] for axis in axes],source_sha256=DIGEST)

def build(rows,lights,out):
    import bpy
    from mathutils import Vector
    if not bpy.app.background:
        raise RuntimeError("Run in background only")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1
    groups, materials = {}, {}
    for group,name,points,faces,color,glow in rows:
        if group not in groups:
            groups[group] = bpy.data.collections.new(group)
            scene.collection.children.link(groups[group])
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(points,[],faces)
        mesh.update()
        if mesh.validate():
            raise ValueError("Invalid mesh "+name)
        obj = bpy.data.objects.new(group+"_"+name,mesh)
        groups[group].objects.link(obj)
        if (color,glow) not in materials:
            mat = bpy.data.materials.new(name+"_finish")
            mat.diffuse_color = color
            mat.use_nodes = True
            shader = mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = color
            shader.inputs["Emission Color"].default_value = glow
            shader.inputs["Emission Strength"].default_value = 1
            materials[color,glow] = mat
        mesh.materials.append(materials[color,glow])
    for light in lights:
        bpy.ops.object.light_add(type="POINT",location=pose(light))
        lamp = bpy.context.object.data
        lamp.energy = 1800
        lamp.color = tuple(map(float,light.findtext("diffuse").split()[:3]))
        lamp.shadow_soft_size = 1
    scene.world = bpy.data.worlds.new("Hall ambient")
    scene.world.color = (.35,.38,.42)
    for name,pos,target,lens in [("Pump 01",(6,4,1.8),(4.5,8,1),35),
                                 ("Overview",(15,-12,32),(15,10,2),32)]:
        bpy.ops.object.camera_add(location=pos)
        cam = bpy.context.object
        cam.name,cam.data.lens = name,lens
        cam.rotation_euler = (Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
        scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    scene.render.resolution_x,scene.render.resolution_y = 960,540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Hall.blend"))
    for name in ("Overview","Pump 01"):
        scene.camera = bpy.data.objects[name]
        scene.render.filepath = str(out/(name+".png"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    path = Path(sys.argv[sys.argv.index("--")+1])
    rows,lights = load(path)
    report = json.dumps(summary(rows),indent=2)
    print(report)
    if "--check" not in sys.argv:
        out = Path(tempfile.mkdtemp(prefix="Hall_",dir=ROOT))
        print("OUTPUT",out,flush=True)
        build(rows,lights,out)
        (out/"verified.json").write_text(report)
        print("HALL READY",out)
