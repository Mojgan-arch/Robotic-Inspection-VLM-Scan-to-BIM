"""Install the prepared planar track on a Stage 3.1 copy."""
from pathlib import Path
import csv, hashlib, json, math, sys, tempfile

ROOT = Path(__file__).resolve().parent

def read(folder):
    meta = json.loads((folder/"timeline.json").read_text())
    path = folder/"track.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest()!=meta["track_sha256"]:
        raise ValueError("Track digest mismatch")
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=meta["frames"] or any(int(r["frame"])!=i for i,r in enumerate(rows,1)):
        raise ValueError("Frame mismatch")
    return rows,meta

def pose(row):
    return tuple(float(row[k]) for k in ("x","y","yaw"))

def apply(scene,rows,meta):
    import bpy
    from mathutils import Vector
    robot = scene.objects["Go2"]
    z = robot.location.z
    if robot.parent or robot.animation_data or math.dist(pose(rows[0]),(*robot.location.xy,robot.rotation_euler.z))>.001:
        raise ValueError("Expected unanimated Stage 3.1 Go2 at the recorded start")
    scene.frame_start,scene.frame_end = 1,len(rows)
    scene.render.fps,scene.render.fps_base = meta["fps"],1.
    scene.render.use_motion_blur = False
    for frame,row in enumerate(rows,1):
        x,y,yaw = pose(row)
        robot.location = (x,y,z)
        robot.rotation_euler.z = yaw
        for prop,index in (("location",0),("location",1),("rotation_euler",2)):
            if not robot.keyframe_insert(data_path=prop,index=index,frame=frame):
                raise RuntimeError(prop)
    anim = robot.animation_data
    bag = anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    cut = meta["events"]["RESUME_CUT"]
    for curve in bag.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "CONSTANT" if point.co.x==cut-1 else "LINEAR"
        curve.update()
    def camera(name,pos):
        obj = bpy.data.objects.new(name,bpy.data.cameras.new(name))
        scene.collection.objects.link(obj)
        obj.location = pos
        return obj
    top = camera("Path follow",(0,0,2.1))
    top.data.type = "ORTHO"
    top.data.ortho_scale = 3.3
    constraint = top.constraints.new("COPY_LOCATION")
    constraint.target = robot
    constraint.use_z = False
    side = camera("Inspection witness",(1.65,4.35,1.58))
    side.rotation_euler = (Vector((3.75,6.65,.53))-side.location).to_track_quat("-Z","Y").to_euler()
    side.data.lens = 24
    scene.camera = top
    scene.timeline_markers.new("START",frame=1).camera = top
    scene.timeline_markers.new("Inspection view",frame=meta["events"]["scan_A"]-12).camera = side
    for label,frame in meta["events"].items():
        scene.timeline_markers.new(label,frame=frame)
    for frame in [1,cut-1,cut,*meta["events"].values(),len(rows)]:
        scene.frame_set(frame)
        if math.dist((*robot.location.xy,robot.rotation_euler.z),pose(rows[frame-1]))>1e-4:
            raise RuntimeError("Playback mismatch at "+str(frame))
    scene.frame_set(1)
    return top,side

def main(source):
    import bpy
    if not bpy.app.background or source.name!="Hall_Go2_Realism.blend":
        raise ValueError("Run on the Stage 3.1 scene in background mode")
    rows,meta = read(ROOT)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    top,side = apply(scene,rows,meta)
    out = Path(tempfile.mkdtemp(prefix="Path_",dir=ROOT))
    print("OUTPUT",out,flush=True)
    scene.render.filepath = "//playback/"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Hall_Go2_Path.blend"))
    scene.cycles.samples = 16
    scene.render.resolution_x,scene.render.resolution_y = 960,540
    for key in ("scan_A","scan_B","scan_C"):
        scene.frame_set(meta["events"][key])
        scene.camera = side
        scene.render.filepath = str(out/(key+".png"))
        bpy.ops.render.render(write_still=True)
    (out/"playback.json").write_text(json.dumps(meta,indent=2))
    print("TRAJECTORY READY",out)

if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]).resolve())
