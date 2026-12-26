"""Go2 rigid-link FK rig for the pinned V3.1 simulation."""
import csv, hashlib, io, json, math, sys, tempfile, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np

SHA = "9fbdd93cccec5caed8afd350c00e849472d8220c673d4ec10cef96e60afb886b"
TRAVEL = "outputs/robotics/unitree_go2/guided_20261223_170637/travel.csv"
LEGS = {"lf":(1,1),"rf":(1,-1),"lh":(-1,1),"rh":(-1,-1)}
LASER = ("VLP16_base_1","VLP16_base_2","VLP16_scan")

def dae(data):
    doc = ET.fromstring(data.replace(b"<STL_BINARY>",b"STL_BINARY"))
    for n in doc.iter():
        n.tag = n.tag.split("}")[-1]
    mesh = doc.find(".//geometry/mesh")
    ref = mesh.find("vertices/input[@semantic='POSITION']").get("source")[1:]
    raw = mesh.findtext(f"source[@id='{ref}']/float_array")
    xyz = np.fromstring(raw,sep=" ").reshape(-1,3)
    mat = np.fromstring(doc.findtext(".//visual_scene/node/matrix"),sep=" ").reshape(4,4)
    xyz = xyz @ mat[:3,:3].T + mat[:3,3]
    blocks = []
    for part in mesh.findall("triangles")+mesh.findall("polylist"):
        stride = 1+max(int(i.get("offset")) for i in part.findall("input"))
        col = int(part.find("input[@semantic='VERTEX']").get("offset"))
        ids = np.fromstring(part.findtext("p"),dtype=int,sep=" ").reshape(-1,stride)[:,col]
        if any(int(v)!=3 for v in part.findtext("vcount","").split()):
            raise ValueError("Non-triangle polygon")
        blocks.append(ids.reshape(int(part.get("count")),3))
    faces = np.vstack(blocks)
    if faces.min()<0 or faces.max()>=len(xyz) or not np.isfinite(xyz).all():
        raise ValueError("Invalid mesh")
    keep = np.unique(np.sort(faces,axis=1),axis=0,return_index=True)[1]
    return xyz,faces[np.sort(keep)]

def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Lab archive mismatch")
    with zipfile.ZipFile(path) as z:
        def read(name):
            return z.read(next(n for n in z.namelist() if n.endswith("/"+name)))
        c = {}
        for node in ET.fromstring(read("const.xacro")).iter():
            if node.tag.endswith("}property"):
                try:
                    c[node.get("name")] = float(node.get("value"))
                except ValueError:
                    continue
        row = next(csv.DictReader(io.StringIO(z.read(TRAVEL).decode())))
        start = [float(row[k]) for k in ("x","y","yaw")]
        meshes = {n:dae(read(n+".dae")) for n in ("trunk","hip","thigh","thigh_mirror","calf",*LASER)}
    return c,start,meshes

def plan(c,start,meshes):
    q = .98
    length = c["thigh_length"]
    assert length==c["calf_length"]
    # Ground the lowest visual vertex of the pitched lower leg.
    v = meshes["calf"][0]
    depth = max(c["foot_radius"], -np.min(np.sin(q)*v[:,0]+np.cos(q)*(v[:,2]+length)))
    height = 2*length*math.cos(q)+depth
    joints = {}
    for leg,(end,side) in LEGS.items():
        parent = "Go2"
        for kind,index,angle,offset in (
            ("hip",0,0,(end*c["leg_offset_x"],side*c["leg_offset_y"],0)),
            ("thigh",1,q,(0,side*c["thigh_offset"],0)),
            ("calf",1,-2*q,(0,0,-length))):
            lo,hi = (c[kind+"_position_"+s] for s in ("min","max"))
            if not lo<=angle<=hi:
                raise ValueError(kind)
            key = leg+"_"+kind
            joints[key] = (parent,offset,index,angle,lo,hi)
            parent = key
    return float(height),joints

def build(hall,data,out):
    import bpy
    from mathutils import Vector
    if not bpy.app.background:
        raise RuntimeError("Background only")
    c,start,meshes = data
    height,joints = plan(*data)
    bpy.ops.wm.open_mainfile(filepath=str(hall),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    if "Go2" in bpy.data.objects or "building_part11" not in scene.objects:
        raise ValueError("Select the original Stage 1 Hall.blend")
    group = bpy.data.collections.new("Go2 FK")
    scene.collection.children.link(group)
    nodes = {}
    def add(name,parent,loc,mesh=None):
        obj = bpy.data.objects.new(name,mesh)
        group.objects.link(obj)
        if parent:
            obj.parent = nodes[parent]
        obj.location = loc
        if mesh is None:
            obj.empty_display_type = "PLAIN_AXES"
            obj.empty_display_size = .045
        nodes[name] = obj
        return obj
    root = add("Go2",None,(*start[:2],height))
    root.rotation_euler.z = start[2]
    root.empty_display_size = .35
    for key,(parent,offset,index,angle,lo,hi) in joints.items():
        obj = add(key,parent,offset)
        obj.rotation_euler[index] = angle
        obj.lock_location = obj.lock_scale = (True,)*3
        obj.lock_rotation = tuple(i!=index for i in range(3))
        limit = obj.constraints.new("LIMIT_ROTATION")
        limit.owner_space = "LOCAL"
        for i,axis in enumerate("xyz"):
            setattr(limit,"use_limit_"+axis,True)
            setattr(limit,"min_"+axis,lo if i==index else 0)
            setattr(limit,"max_"+axis,hi if i==index else 0)
    parts = {}
    for name,(xyz,faces) in meshes.items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(xyz.tolist(),[],faces.tolist())
        mesh.update()
        if mesh.validate():
            raise ValueError("Mesh corrected: "+name)
        mat = bpy.data.materials.new(name+" finish")
        shade = .055 if name in (*LASER,"calf") else .55
        mat.diffuse_color = (shade,shade,shade,1)
        mesh.materials.append(mat)
        parts[name] = mesh
    add("Body","Go2",(0,0,0),parts["trunk"])
    for name in LASER:
        add(name,"Go2",(.2,0,.08),parts[name])
    add("D455 mount","Go2",(.28,0,.062))
    for leg,(end,side) in LEGS.items():
        hip = add(leg+" cover",leg+"_hip",(0,0,0),parts["hip"])
        hip.rotation_euler = (math.pi if side<0 else 0,math.pi if end<0 else 0,0)
        add(leg+" upper",leg+"_thigh",(0,0,0),parts["thigh" if side>0 else "thigh_mirror"])
        add(leg+" lower",leg+"_calf",(0,0,0),parts["calf"])
        add(leg+" foot",leg+"_calf",(0,0,-c["calf_length"]))
    bpy.context.view_layer.update()
    ground = {}
    for leg,(end,side) in LEGS.items():
        obj = nodes[leg+" lower"]
        ground[leg] = min((obj.matrix_world @ v.co).z for v in obj.data.vertices)
        foot = root.matrix_world.inverted() @ nodes[leg+" foot"].matrix_world.translation
        if abs(ground[leg])>.003 or abs(foot.x-end*.1934)>.001 or abs(foot.y-side*.142)>.001:
            raise ValueError((leg,ground[leg],list(foot)))
    cam = add("Go2 portrait","Go2",(1.12,-.93,.55),bpy.data.cameras.new("Portrait"))
    cam.rotation_euler = (Vector((0,0,-.055))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens = 42
    scene.camera = cam
    scene.cycles.samples = 12
    scene.render.filepath = str(out/"Go2.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Hall_Go2.blend"))
    bpy.ops.render.render(write_still=True)
    (out/"rig.json").write_text(json.dumps(dict(start=start,height=height,joints=joints,ground=ground),indent=2))
    print("GO2 READY",out)

if __name__=="__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    data = load(Path(args[0]))
    height,joints = plan(*data)
    print("Height",height,"start",data[1],"joints",len(joints))
    if args[1]!="--check":
        build(Path(args[1]).resolve(),data,Path(tempfile.mkdtemp(prefix="Rig_",dir=Path(__file__).resolve().parent)))

