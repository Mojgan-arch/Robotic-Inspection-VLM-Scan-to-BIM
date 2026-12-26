"""Render-only replay overlays. No live inference or robot control."""
from pathlib import Path
import json,sys,tempfile
import numpy as np
ROOT = Path(__file__).resolve().parent

def window(obj,start,end):
    for frame,hidden in ((start-1,True),(start,False),(end,False),(end+1,True)):
        obj.hide_render = obj.hide_viewport = hidden
        for key in ("hide_render","hide_viewport"):
            obj.keyframe_insert(data_path=key,frame=frame)

def material(name,color,power=1,image=None):
    import bpy
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color,1)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    light = tree.nodes.new("ShaderNodeEmission")
    light.inputs["Color"].default_value = (*color,1)
    light.inputs["Strength"].default_value = power
    if image:
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image))
        tex.image.pack()
        tree.links.new(tex.outputs["Color"],light.inputs["Color"])
    tree.links.new(light.outputs[0],tree.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return mat

def overlay(scene,meta):
    import bpy
    group = bpy.data.collections.new("06 Recorded evidence")
    scene.collection.children.link(group)
    cam = scene.camera
    corners = cam.data.view_frame(scene=scene)
    def width(depth):
        return 2*abs(corners[0].x)*(1 if cam.data.type=="ORTHO" else depth/abs(corners[0].z))
    cyan = material("Laser",(.012,.8,1),2)
    white = material("Text",(.9,.95,1),1.6)
    gold = material("Alert",(1,.48,.045),1.7)
    dark = material("Panel",(.006,.016,.034))
    def add(name,data,mat,parent,span):
        obj = bpy.data.objects.new(name,data)
        group.objects.link(obj)
        obj.parent = parent
        data.materials.append(mat)
        for k in ("shadow","diffuse","glossy","transmission","volume_scatter"):
            setattr(obj,"visible_"+k,False)
        if span:
            window(obj,*span)
        return obj
    def panel(name,x,y,w,h,mat,span=None):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(0,0,0),(w,0,0),(w,h,0),(0,h,0)],[],[(0,1,2,3)])
        uv = mesh.uv_layers.new()
        for loop,coord in zip(uv.uv,[(0,0),(1,0),(1,1),(0,1)]):
            loop.vector = coord
        obj = add(name,mesh,mat,cam,span)
        size = width(.155)
        obj.location = (size*x,size*y,-.155)
        obj.scale = (size,)*3
    def text(msg,x,y,s,mat,span=None):
        data = bpy.data.curves.new(msg,"FONT")
        data.body,data.size = msg,1
        obj = add(msg,data,mat,cam,span)
        size = width(.13)
        obj.location = (size*x,size*y,-.13)
        obj.scale = (size*s,)*3
    dx,dy = (.49,-.34) if cam.data.type=="ORTHO" else (0,0)
    panel("Decision",dx-.479,dy+.174,.47,.088,dark)
    text("GO2   /   QWEN3-VL   +   SIMULATION REPLAY",dx-.465,dy+.24,.013,cyan)
    for i,e in enumerate(meta["events"]):
        end = meta["events"][i+1]["frame"]-1 if i+1<len(meta["events"]) else scene.frame_end
        span = (e["frame"],end)
        label = f"{i:02d}    {e['action'].replace('_',' ')}"
        text(label,dx-.465,dy+.209,.024,white,span)
        outcome = e["outcome"].upper()
        if e["action"]=="CHECK":
            outcome = "INSPECTING"
        text(e["cue"].replace("_"," ").upper()+"   /   "+outcome,dx-.465,dy+.185,.014,
             gold if outcome=="OBSTACLE" else cyan,span)
    for s in meta["scans"]:
        k,start,end = s["letter"],s["start"],s["end"]
        span = (start,end)
        image = material("D455 "+k,(.1,.24,.32),1,ROOT/(k+".png"))
        panel("RGB "+k,.235,.082,.24,.18,image,span)
        panel("Scan",-.479,-.259,.58,.066,dark,span)
        text(f"SCAN {k}    /    VELODYNE    {s['returns']} POINTS    /    8 m",-.465,-.218,.016,cyan,span)
        text("D455    /    "+s["tag"]+"    /    ARCHIVED CAPTURE",-.465,-.244,.018,white,(start+16,end))
        points = np.load(ROOT/(k+".npy"),allow_pickle=False)
        # Reveal angular batches over 1.5 s. Each batch is from the same snapshot.
        r = .027 if cam.data.type=="ORTHO" else .009
        for j,chunk in enumerate(np.array_split(points,18)):
            verts,faces = [],[]
            for x,y,z in chunk:
                offset = len(verts)
                verts.extend([(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
                for a,b in ((0,2),(2,1),(1,3),(3,0)):
                    faces.extend([(offset+a,offset+b,offset+4),(offset+b,offset+a,offset+5)])
            name = f"Returns {k} {j:02d}"
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(verts,[],faces)
            mesh.update()
            cloud = add(name,mesh,cyan,scene.objects["Go2"],(start+j*2,end))
            cloud.location = (.2,0,.1177)
            beams = bpy.data.curves.new("Sweep "+name,"CURVE")
            beams.dimensions = "3D"
            beams.bevel_depth = r*.16
            beams.bevel_resolution = 0
            for point in chunk[::42]:
                ray = beams.splines.new("POLY")
                ray.points.add(1)
                ray.points[0].co = (0,0,0,1)
                ray.points[1].co = (*point,1)
            sweep = add("Sweep "+name,beams,cyan,scene.objects["Go2"],(start+j*2,start+j*2+2))
            sweep.location = cloud.location
    if meta["state"]=="COMPLETE" and meta["identity"]=="TAG_MATCH":
        span = (scene.frame_end-35,scene.frame_end)
        panel("Report",.119,-.259,.356,.066,dark,span)
        text("P-01   /   MISSION COMPLETE",.129,-.22,.018,cyan,span)
        text("SIMULATION   /   NO FORMAL APPROVAL",.129,-.244,.012,white,span)

def main(folder):
    import bpy
    if not bpy.app.background:
        raise RuntimeError("Run in background")
    meta = json.loads((ROOT/"evidence.json").read_text())
    out = Path(tempfile.mkdtemp(prefix="Replay_",dir=ROOT))
    print("OUTPUT",out,flush=True)
    for view in ("Rear","WholeHall"):
        bpy.ops.wm.open_mainfile(filepath=str(folder/(view+".blend")),load_ui=False,use_scripts=False)
        scene = bpy.context.scene
        if scene.frame_end!=1996 or scene.camera.name!=view or scene.render.fps!=24:
            raise ValueError("Expected Stage 5.1 "+view)
        for s in meta["scans"]:
            if scene.timeline_markers["scan_"+s["letter"]].frame!=s["start"]:
                raise ValueError("Wrong capture frame")
        overlay(scene,meta)
        scene.frame_set(1)
        scene.render.filepath = "//"+view+"_frames/frame_"
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(view+"_VLM.blend")),copy=True)
        scene.cycles.samples = 16
        scene.render.resolution_percentage = 75
        for frame in ([164,1628,1980] if view=="Rear" else [1780]):
            scene.frame_set(frame)
            scene.render.filepath = str(out/f"{view}_{frame}.png")
            bpy.ops.render.render(write_still=True)
    print("EVIDENCE READY",out)

if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]).resolve())

