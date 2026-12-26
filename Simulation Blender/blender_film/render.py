"""Blender background worker. Original projects stay on disk unchanged."""
import bpy, sys, json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from film import valid

def device(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX","CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            found = [d for d in prefs.devices if d.type==backend]
            if found:
                for d in prefs.devices:
                    d.use = d.type==backend
                scene.cycles.device = "GPU"
                print("DEVICE",backend,found[0].name)
                return
        except (TypeError,RuntimeError,ValueError):
            continue
    scene.cycles.device = "CPU"
    print("DEVICE CPU")

def title(scene):
    cam = scene.camera
    w = cam.data.ortho_scale
    def layer(data,name,pos,color):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        tree = mat.node_tree
        light = tree.nodes.new("ShaderNodeEmission")
        light.inputs[0].default_value = (*color,1)
        tree.links.new(light.outputs[0],next(n for n in tree.nodes if n.type=="OUTPUT_MATERIAL").inputs[0])
        data.materials.append(mat)
        obj = bpy.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        obj.parent = cam
        obj.location = pos
        obj.visible_shadow = obj.visible_diffuse = obj.visible_glossy = False
        return obj
    panel = bpy.data.meshes.new("Slate")
    panel.from_pydata([(0,0,0),(.46*w,0,0),(.46*w,.1*w,0),(0,.1*w,0)],[],[(0,1,2,3)])
    group = [layer(panel,"Slate",(-.48*w,.16*w,-.24),(.003,.011,.024))]
    for msg,y,size,col in [("P-01    /    ROBOTIC INSPECTION",.209,.027,(1,1,1)),
                           ("GO2     +     VISION LANGUAGE MODEL     /     SCAN TO BIM",.18,.013,(.02,.92,1))]:
        txt = bpy.data.curves.new("Type","FONT")
        txt.body,txt.size = msg,size*w
        group.append(layer(txt,msg,(-.465*w,y*w,-.20),col))
    return group

def camera(cam,label,t):
    from layout import shot
    root = cam.parent.matrix_world
    pos = root.translation
    eye,target = shot(label,t,pos.x,pos.y)
    inv = root.inverted()
    cam.location = inv @ Vector(eye)
    cam.rotation_euler = (inv @ Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()

def render(job,out):
    for view,path in job["sources"].items():
        pending = [r for r in job["rows"] if r[1]==view and not valid(out/f"{r[0]:04}.png",job["width"])]
        if not pending:
            continue
        bpy.ops.wm.open_mainfile(filepath=path,load_ui=False,use_scripts=False)
        s = bpy.context.scene
        if s.camera.name!=view or s.render.fps!=24 or s.frame_end!=(384 if view=="Inspection" else 1996):
            raise ValueError("Unexpected source "+path)
        if view!="Inspection":
            for k,f in zip("ABC",(1604,1730,1925)):
                if s.timeline_markers["scan_"+k].frame!=f:
                    raise ValueError("Unexpected capture timing")
        s.render.engine = "CYCLES"
        s.render.resolution_x,s.render.resolution_y = job["width"],job["width"]*9//16
        s.render.resolution_percentage = 100
        s.render.image_settings.file_format = "PNG"
        s.render.image_settings.color_mode = "RGB"
        s.render.use_file_extension = True
        s.render.film_transparent = False
        s.render.use_persistent_data = True
        s.cycles.samples,s.cycles.use_denoising = job["samples"],True
        if view=="Rear":
            reframe(s.camera)
        from graphics import Display
        display = Display(s,view)
        device(s)
        slate = title(s) if view=="WholeHall" else []
        for n,_,frame,label,t in pending:
            s.frame_set(frame)
            for obj in slate:
                obj.hide_render = label!="Establish"
            if view=="Rear":
                camera(s.camera,label,t)

            bpy.context.view_layer.update()
            display.draw(frame,label)
            tmp = out/f"{n:04}.partial.png"
            s.render.filepath = str(tmp)
            bpy.ops.render.render(write_still=True)
            if not valid(tmp,job["width"]):
                raise RuntimeError(str(tmp))
            tmp.replace(out/f"{n:04}.png")

def reframe(cam):
    factor = cam.data.lens/19.0
    cam.data.lens = 19.0
    for obj in cam.children:
        if any(c.name=="06 Recorded evidence" for c in obj.users_collection):
            obj.location.x *= factor
            obj.location.y *= factor
            obj.scale *= factor

manifest = Path(sys.argv[sys.argv.index("--")+1])
render(json.loads(manifest.read_text()),manifest.parent)




