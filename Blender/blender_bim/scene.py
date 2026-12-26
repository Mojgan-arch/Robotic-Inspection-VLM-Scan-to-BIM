"""Standalone 16-second Pump 01 reconstruction insert."""
import json, hashlib, math, tempfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent
COLORS = [(.15,.32,.49),(1,.19,.035),(.015,.54,.56),(.98,.68,.12),(.23,.49,1),(.78,.28,.8),(.07,.37,.69)]
SHOTS = [(1,"01   /   RGB-D FUSION","D455    /    A + B + C    /    16,521 displayed samples"),
         (97,"02   /   COMPONENTS","Base    /    Casing    /    Drive    /    Coupling candidate    /    Side + upper connectors"),
         (169,"03   /   PARAMETRIC FIT","11 pump solids    +    5 pipe and fitting solids    /    Dimensions in metres"),
         (265,"04   /   IFC4","6 proxy products    +    3 fittings    +    2 pipe segments    /    P01.ifc")]

def lines(p):
    c = np.array(p["center"])
    if p["shape"]=="box":
        h = np.array(p["size"])/2
        corners = np.array([c+h*[1 if i&(1<<k) else -1 for k in range(3)] for i in range(8)])
        return [corners[[i,i^j]] for i in range(8) for j in (1,2,4) if not i&j]
    axis = p["axis"]
    rings = []
    t = np.linspace(0,2*np.pi,65)
    for sign,r in zip((-1,1),p["radii"]):
        ring = np.tile(c,(65,1))
        ring[:,axis] += sign*p["length"]/2
        ring[:,(axis+1)%3] += r*np.cos(t)
        ring[:,(axis+2)%3] += r*np.sin(t)
        rings.append(ring)
    return rings+[np.array([a,b]) for a,b in zip(rings[0][::8][:-1],rings[1][::8][:-1])]

def show(obj,start,end):
    for frame,hide in [(start-1,True),(start,False),(end,False),(end+1,True)]:
        obj.hide_render = obj.hide_viewport = hide
        for key in ("hide_render","hide_viewport"):
            obj.keyframe_insert(data_path=key,frame=frame)

def build():
    import bpy
    from mathutils import Vector
    if not bpy.app.background:
        raise RuntimeError("Use background mode")
    d = json.loads((ROOT/"geometry.json").read_text())
    if hashlib.sha256((ROOT/"P01.ifc").read_bytes()).hexdigest()!=d["ifc_sha256"]:
        raise ValueError("Unexpected IFC")
    points = np.load(ROOT/"cloud.npy",allow_pickle=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.frame_start,s.frame_end,s.render.fps = 1,384,24
    s.render.engine = "CYCLES"
    s.cycles.samples,s.cycles.use_denoising = 64,True
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage = 1920,1080,100
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = "//frames/BIM_"
    s.world = bpy.data.worlds.new("Midnight")
    s.world.color = (.009,.02,.042)
    def add(name,data,mat=None):
        obj = bpy.data.objects.new(name,data)
        s.collection.objects.link(obj)
        if mat:
            data.materials.append(mat)
        return obj
    def surface(name,color,power=0):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*color,1)
        m.use_nodes = True
        node = next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        node.inputs["Base Color"].default_value = (*color,1)
        node.inputs["Metallic"].default_value = .38
        node.inputs["Roughness"].default_value = .31
        if power:
            node.inputs["Base Color"].default_value = (0,0,0,1)
            node.inputs["Emission Color"].default_value = (*color,1)
            node.inputs["Emission Strength"].default_value = power
        return m
    def mesh(name,v,f,mat):
        data = bpy.data.meshes.new(name)
        data.from_pydata(v,[],f)
        data.update()
        return add(name,data,mat)
    def wire(name,paths,mat,radius):
        data = bpy.data.curves.new(name,"CURVE")
        data.dimensions = "3D"
        data.bevel_depth,data.bevel_resolution = radius,0
        for path in paths:
            curve = data.splines.new("POLY")
            curve.points.add(len(path)-1)
            for pt,xyz in zip(curve.points,path):
                pt.co = (*xyz,1)
        return add(name,data,mat)
    cyan = surface("Signal",(.015,.72,1),1.8)
    white = surface("Type",(.8,.92,1),1.4)
    inks = [surface("Class "+str(i),c,1.4) for i,c in enumerate(COLORS)]
    coats = [surface("Product "+str(i),c) for i,c in enumerate(COLORS)]
    grid = []
    for a in np.arange(-5,5.1,.25):
        grid.extend([[(a,-5,-.17),(a,5,-.17)],[(-5,a,-.17),(5,a,-.17)]])
    wire("250 mm grid",grid,surface("Grid",(.024,.068,.11),.6),.0014)
    pivot = add("Orbit",None)
    pivot.location = (-.36,.5,.54)
    cam = add("Inspection",bpy.data.cameras.new("Inspection"))
    cam.parent = pivot
    cam.location = (0,-6,1.85)
    cam.rotation_euler = (-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type,cam.data.ortho_scale = "ORTHO",5.2
    s.camera = cam
    for frame,deg in [(1,-13),(169,0),(384,21)]:
        pivot.rotation_euler.z = math.radians(deg)
        pivot.keyframe_insert(data_path="rotation_euler",index=2,frame=frame)
    for i,(pos,watts,tint) in enumerate([((-2,-3,4),460,(1,.89,.76)),((2,2,3),620,(.52,.8,1)),((3,-2,1.5),180,(.8,.91,1))]):
        lamp = add("Panel "+str(i),bpy.data.lights.new("Softbox","AREA"))
        lamp.location = pos
        lamp.data.energy,lamp.data.size,lamp.data.color = watts,3,tint
        lamp.rotation_euler = (pivot.location-Vector(pos)).to_track_quat("-Z","Y").to_euler()
    def caption(msg,x,y,size,mat,start,end):
        data = bpy.data.curves.new(msg,"FONT")
        data.body,data.size = msg,size
        obj = add(msg,data,mat)
        obj.parent,obj.location = cam,(x,y,-.4)
        obj.visible_shadow = False
        show(obj,start,end)
    caption("P-01    /    SCAN TO BIM                                     GO2    +    SIMULATED INSPECTION",-2.41,1.255,.084,cyan,1,384)
    for j,(start,title,detail) in enumerate(SHOTS):
        end = SHOTS[j+1][0]-1 if j<3 else 384
        s.timeline_markers.new(title,frame=start)
        caption(title,-2.41,-1.12,.119,white,start,end)
        caption(detail,-2.41,-1.31,.074,cyan,start,end)
    offsets = np.vstack([np.eye(3),-np.eye(3)])*.006
    tris = np.array([[x,y,z] for x in (0,3) for y in (1,4) for z in (2,5)])
    tris[[1,2,4,7]] = tris[[1,2,4,7],::-1]
    for i,label in enumerate(d["labels"]):
        xyz = points[points[:,3]==i+1,:3]
        v = (xyz[:,None,:]+offsets).reshape(-1,3)
        f = (tris+6*np.arange(len(xyz))[:,None,None]).reshape(-1,3)
        obj = mesh(label+" points",v.tolist(),f.tolist(),cyan)
        show(obj,1,96)
        clone = add(label+" classified",obj.data.copy(),None)
        clone.data.materials[0] = inks[i]
        show(clone,97,181+5*i)
    for j,p in enumerate(d["parts"]):
        i = d["labels"].index(p["owner"]) if p["owner"] in d["labels"] else 6
        obj = wire("Fit "+p["name"],lines(p),inks[i],.0035)
        obj["parameters_m"] = json.dumps(p)
        show(obj,169+4*j,264+3*i)
    for item in d["items"]:
        i = d["labels"].index(item["name"]) if item["name"] in d["labels"] else 6
        obj = mesh(item["name"],item["verts"],item["faces"],coats[i])
        obj["GlobalId"],obj["IFC_Class"] = item["guid"],item["kind"]
        show(obj,265+3*i,384)
    s.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                space.region_3d.view_perspective = "CAMERA"
    out = Path(tempfile.mkdtemp(prefix="BIM_",dir=ROOT))
    print("OUTPUT",out,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"P01_Reconstruction.blend"))
    s.cycles.samples,s.render.resolution_percentage = 16,75
    for frame in (48,135,245,325):
        s.frame_set(frame)
        s.render.filepath = str(out/f"BIM_{frame}.png")
        bpy.ops.render.render(write_still=True)
    print("BIM READY",out)

if __name__=="__main__":
    build()

