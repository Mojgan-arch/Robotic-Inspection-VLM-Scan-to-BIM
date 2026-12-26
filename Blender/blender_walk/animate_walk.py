"""Stage 5 background bake. Only the copied playback scene is edited."""
import csv, hashlib, json, sys, tempfile, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def read(folder):
    meta = json.loads((folder/"walk.json").read_text())
    path = folder/"walk.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest()!=meta["walk_sha256"]:
        raise ValueError("Walk checksum mismatch")
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=meta["frames"] or not all(math.isfinite(float(x)) for r in rows for x in r.values()):
        raise ValueError("Invalid gait")
    return rows,meta

def bake(scene,rows,meta):
    import bpy
    root = scene.objects["Go2"]
    joints = {k:scene.objects[k] for k in list(rows[0])[3:]}
    scene.frame_set(1)
    if len(joints)!=12 or scene.frame_end!=len(rows) or abs(root.location.z-.26122348)>.0001:
        raise ValueError("Unexpected Stage 4 rig")
    for label,frame in meta["events"].items():
        if scene.timeline_markers[label].frame!=frame:
            raise ValueError("Timeline mismatch")
    root.animation_data_clear()
    for frame,row in enumerate(rows,1):
        root.location.x,root.location.y = float(row["x"]),float(row["y"])
        root.rotation_euler.z = float(row["yaw"])
        for prop,i in (("location",0),("location",1),("rotation_euler",2)):
            root.keyframe_insert(data_path=prop,index=i,frame=frame)
        for key,obj in joints.items():
            axis = 0 if key.endswith("_hip") else 1
            obj.rotation_euler[axis] = float(row[key])
            obj.keyframe_insert(data_path="rotation_euler",index=axis,frame=frame)
    for obj in [root,*joints.values()]:
        anim = obj.animation_data
        bag = anim.action.layers[0].strips[0].channelbag(anim.action_slot)
        for curve in bag.fcurves:
            for pt in curve.keyframe_points:
                pt.interpolation = "CONSTANT" if pt.co.x==meta["events"]["RESUME_CUT"]-1 else "LINEAR"
            curve.update()
    # Check actual evaluated joint transforms, including constraints.
    for frame in [1,164,760,1411,*meta["events"].values(),len(rows)]:
        scene.frame_set(frame)
        row = rows[frame-1]
        for key,obj in joints.items():
            axis = 0 if key.endswith("_hip") else 1
            if abs(obj.rotation_euler[axis]-float(row[key]))>.0001:
                raise RuntimeError((key,frame))
        for leg in ("lf","rf","lh","rh"):
            link = scene.objects[leg+" lower"]
            bottom = min((link.matrix_world @ v.co).z for v in link.data.vertices)
            if not -.001<bottom<.046:
                raise RuntimeError((frame,leg,bottom))

def camera(scene):
    import bpy
    from mathutils import Vector
    cam = bpy.data.objects.new("Gait side",bpy.data.cameras.new("Gait side"))
    scene.collection.objects.link(cam)
    cam.parent = scene.objects["Go2"]
    cam.location = (.38,1.08,.24)
    cam.rotation_euler = (Vector((.075,0,-.045))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens = 35
    scene.timeline_markers["START"].camera = cam
    scene.frame_set(1)
    scene.camera = cam
    return cam

def main(path):
    import bpy
    if not bpy.app.background or path.name!="Hall_Go2_Path.blend":
        raise RuntimeError("Stage 4 background input required")
    rows,meta = read(ROOT)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    bake(scene,rows,meta)
    cam = camera(scene)
    out = Path(tempfile.mkdtemp(prefix="Walk_",dir=ROOT))
    print("OUTPUT",out,flush=True)
    scene.render.fps = meta["fps"]
    scene.render.fps_base = 1
    scene.render.use_motion_blur = False
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 1920,1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//frames/Go2_"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Hall_Go2_Walk.blend"))
    scene.frame_set(164)
    scene.camera = cam
    scene.render.filepath = str(out/"Walk164.png")
    bpy.ops.render.render(write_still=True)
    print("WALK READY",out)

if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]).resolve())
