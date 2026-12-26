"""Install two independent Stage 5.1 views in separate scene copies."""
import sys,tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import animate_walk

def camera(scene,name):
    import bpy
    from mathutils import Vector
    cam = bpy.data.objects.new(name,bpy.data.cameras.new(name))
    scene.collection.objects.link(cam)
    if name=="WholeHall":
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 38
        cam.location = (15,10,7.98)
        cam.data.clip_start = .01
    else:
        cam.parent = scene.objects["Go2"]
        cam.location = (-.72,0,.52)
        cam.rotation_euler = (Vector((.22,0,-.045))-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.lens = 24
        cam.data.clip_start = .02
    return cam

def locator(scene):
    import bpy
    bpy.ops.mesh.primitive_torus_add(major_radius=.51,minor_radius=.032,location=(0,0,7.55))
    ring = bpy.context.object
    ring.name = "Go2 locator"
    ring.visible_shadow = False
    follow = ring.constraints.new("COPY_LOCATION")
    follow.target = scene.objects["Go2"]
    follow.use_z = False
    mat = bpy.data.materials.new("Locator cyan")
    mat.diffuse_color = (.002,.82,1,1)
    mat.use_nodes = True
    bs = next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = mat.diffuse_color
    bs.inputs["Emission Color"].default_value = mat.diffuse_color
    bs.inputs["Emission Strength"].default_value = 1.3
    ring.data.materials.append(mat)
    return ring

def main(path):
    import bpy
    if not bpy.app.background or path.name!="Hall_Go2_Walk.blend":
        raise RuntimeError("Stage 5 input required")
    rows,meta = animate_walk.read(ROOT)
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    for marker in scene.timeline_markers:
        if marker.camera:
            marker.camera = None
    for key in list(rows[0])[3:]:
        scene.objects[key].animation_data_clear()
    animate_walk.bake(scene,rows,meta)
    cams = [camera(scene,name) for name in ("WholeHall","Rear")]
    ring = locator(scene)
    out = Path(tempfile.mkdtemp(prefix="Views_",dir=ROOT))
    print("OUTPUT",out,flush=True)
    for i,cam in enumerate(cams):
        scene.frame_set(1)
        scene.camera = cam
        ring.hide_render = bool(i)
        ring.hide_set(bool(i))
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=="VIEW_3D":
                    space = area.spaces.active
                    space.overlay.show_overlays = False
                    space.camera = cam
                    region = space.region_3d
                    region.view_perspective = "CAMERA"
                    region.view_camera_zoom = 0
                    region.view_camera_offset = (0,0)
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 64
        scene.cycles.use_denoising = True
        scene.render.resolution_x,scene.render.resolution_y = 1920,1080
        scene.render.resolution_percentage = 100
        scene.render.filepath = "//"+cam.name+"_frames/frame_"
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(cam.name+".blend")),copy=True)
        scene.frame_set(1445)
        if scene.camera!=cam:
            raise RuntimeError("Unexpected camera switch")
        scene.render.filepath = str(out/(cam.name+".png"))
        bpy.ops.render.render(write_still=True)
    print("VIEWS READY",out)

if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]).resolve())
