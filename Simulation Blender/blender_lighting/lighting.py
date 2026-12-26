"""Stage 3. Presentation only. Blender 5 background entry point."""
from pathlib import Path
import sys, tempfile, json
from math import radians

# Linear RGB, metallic, roughness, noise scale per metre, bump distance in metres.
FINISH = {
 "Shell":((.52,.56,.63),.18,.32,550,.00008),
 "Logo":((.92,.94,.98),0,.28,400,0),
 "Decal":((.009,.013,.018),0,.35,500,0),
 "Alloy":((.38,.42,.46),.84,.27,340,.00006),
 "Graphite":((.052,.064,.08),.78,.26,300,.00007),
 "Polymer":((.021,.025,.032),0,.43,480,.00014),
 "Rubber":((.009,.011,.014),0,.72,320,.0003),
 "Optics":((.006,.014,.022),.25,.105,200,0),
 "Floor":((.29,.31,.32),0,.51,1.3,.0012),
 "Wall":((.65,.64,.59),0,.76,4,.0008),
 "Steel":((.088,.16,.205),.35,.38,26,.00035),
 "Caution":((.93,.48,.012),.08,.32,55,.00015),
 "Valve":((.63,.036,.012),.13,.32,48,.0003),
 "Pump":((.83,.21,.023),.12,.34,65,.00042),
 "Tank":((.032,.30,.275),.16,.33,18,.00022),
 "Pipe":((.085,.265,.46),.21,.31,45,.00014),
 "Zinc":((.42,.49,.53),.72,.39,85,.00025),
}
HALL = dict(zip([*range(10),*range(11,21)],
 "Steel Steel Steel Zinc Pump Steel Steel Steel Caution Zinc Floor Wall Steel Valve Zinc Pipe Pump Zinc Pipe Tank".split()))
GROUPS = {
 "trunk":[("Shell",59511),("Logo",2320),("Decal",2005),("Graphite",3962),("Polymer",10130)],
 "hip":[("Shell",18972),("Alloy",18056)],
 "thigh":[("Shell",11708),("Alloy",18425)],
 "thigh_mirror":[("Shell",11708),("Alloy",18417)],
 "calf":[("Rubber",2053),("Shell",6512)],
 "VLP16_base_1":[("Graphite",1912)],"VLP16_base_2":[("Graphite",1328)],
 "VLP16_scan":[("Optics",104)]}
VIEWS = {"Hall interior":((1.1,5.9,5.8),(14,10,1.6),24),
         "Pump detail":((3.55,4.65,1.26),(4.5,7.92,.64),34)}

def finish(name,params):
    import bpy
    color,metal,rough,scale,depth = params
    mat = bpy.data.materials.new("03 "+name)
    mat.diffuse_color = (*color,1)
    if not mat.node_tree:
        mat.use_nodes = True
    tree = mat.node_tree
    new,link = tree.nodes.new,tree.links.new
    bs = next(n for n in tree.nodes if n.type=="BSDF_PRINCIPLED")
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Base Color"].default_value = (*color,1)
    if not depth:
        return mat
    coord = new("ShaderNodeTexCoord")
    coord.location = (-1150,0)
    def noise(freq,y):
        tex = new("ShaderNodeTexNoise")
        tex.location = (-900,y)
        tex.inputs["Scale"].default_value = freq
        tex.inputs["Detail"].default_value = 4
        link(coord.outputs["Object"],tex.inputs["Vector"])
        return tex.outputs["Fac"]
    base = noise(scale,260)
    ramp = new("ShaderNodeValToRGB")
    ramp.location = (-570,320)
    contrast = .32 if name in ("Floor","Wall") else .09
    for e,k in zip(ramp.color_ramp.elements,(-1,1)):
        e.position = .5+.26*k
        e.color = (*(min(1,x*(1+k*contrast)) for x in color),1)
    link(base,ramp.inputs["Fac"])
    link(ramp.outputs["Color"],bs.inputs["Base Color"])
    remap = new("ShaderNodeMapRange")
    remap.location = (-560,30)
    remap.inputs["To Min"].default_value = rough-.13
    remap.inputs["To Max"].default_value = rough+.13
    link(base,remap.inputs["Value"])
    link(remap.outputs["Result"],bs.inputs["Roughness"])
    bump = new("ShaderNodeBump")
    bump.location = (-330,-280)
    bump.inputs["Strength"].default_value = .32
    bump.inputs["Distance"].default_value = depth
    link(noise(max(scale,105),-250),bump.inputs["Height"])
    link(bump.outputs["Normal"],bs.inputs["Normal"])
    return mat

def style(scene):
    import bpy
    mats = {k:finish(k,v) for k,v in FINISH.items()}
    for i,name in HALL.items():
        obj = scene.objects[f"building_part{i:02d}"]
        obj.data.materials.clear()
        obj.data.materials.append(mats[name])
    for key,groups in GROUPS.items():
        mesh = bpy.data.meshes[key]
        if len(mesh.polygons)!=sum(n for _,n in groups):
            raise ValueError("Unexpected Stage 2 topology "+key)
        mesh.materials.clear()
        indices = []
        for i,(name,count) in enumerate(groups):
            mesh.materials.append(mats[name])
            indices.extend([i]*count)
        mesh.polygons.foreach_set("material_index",indices)
        mesh.update()

def lighting(scene):
    import bpy
    from mathutils import Vector
    for obj in scene.objects:
        if obj.type=="LIGHT":
            obj.hide_render = True
    scene.world.use_nodes = True
    bg = next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value = (.58,.72,1,1)
    bg.inputs["Strength"].default_value = .26
    group = bpy.data.collections.new("03 Studio")
    scene.collection.children.link(group)
    def place(name,data,pos,target):
        obj = bpy.data.objects.new(name,data)
        group.objects.link(obj)
        obj.location = pos
        obj.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()
        return obj
    def panel(name,pos,target,power,size,tint):
        data = bpy.data.lights.new(name,"AREA")
        data.shape = "RECTANGLE"
        data.size,data.size_y = size
        data.energy,data.color = power,tint
        place(name,data,pos,target)
    for x in (4,11,18,25):
        for y in (4,10,16):
            panel(f"Bay {x}-{y}",(x,y,7.75),(x,y,0),780,(4.2,1.1),(1,.94,.84))
    panel("Pump softbox",(2,5.9,3.8),(4.5,8,.7),240,(2.5,1.4),(1,.84,.67))
    panel("Pump edge",(6.4,9,3.6),(4.5,8,.8),280,(2,.65),(.64,.8,1))
    root = scene.objects["Go2"]
    for name,offset,power,tint in [("Key",(1.2,-.8,1.65),48,(1,.89,.76)),
                                   ("Rim",(-.75,.65,.95),42,(.55,.76,1))]:
        panel(name,root.matrix_world @ Vector(offset),root.matrix_world.translation,power,(1.2,.45),tint)
    for name,(pos,target,lens) in VIEWS.items():
        camera = bpy.data.cameras.new(name)
        camera.lens = lens
        place(name,camera,pos,target)
    scene.camera = scene.objects["Go2 portrait"]
    scene.camera.location = (1.14,-.96,.38)
    scene.camera.rotation_euler = (Vector((0,0,-.045))-scene.camera.location).to_track_quat("-Z","Y").to_euler()

def run(source,final):
    import bpy
    if not bpy.app.background:
        raise RuntimeError("Background only")
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    before = {o.name:o.matrix_world.copy() for o in scene.objects if o.type in ("MESH","EMPTY")}
    style(scene)
    lighting(scene)
    bpy.context.view_layer.update()
    if any(scene.objects[k].matrix_world!=v for k,v in before.items()):
        raise RuntimeError("Transform changed")
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 96 if final else 16
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.render.resolution_x,scene.render.resolution_y = (1920,1080) if final else (960,540)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                space.region_3d.view_perspective = "CAMERA"
    out = Path(tempfile.mkdtemp(prefix="Light_",dir=Path(__file__).resolve().parent))
    print("OUTPUT",out,flush=True)
    scene.render.filepath = "//Go2.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Hall_Go2_Lit.blend"))
    for name,file in [("Go2 portrait","Go2"),("Pump detail","Pump01"),("Hall interior","Hall")]:
        scene.camera = scene.objects[name]
        scene.render.filepath = str(out/(file+".png"))
        bpy.ops.render.render(write_still=True)
        if not Path(scene.render.filepath).is_file():
            raise RuntimeError(file)
    (out/"lighting.json").write_text(json.dumps(dict(source=str(source),samples=scene.cycles.samples,
        transforms_checked=len(before),materials=FINISH,views=VIEWS),indent=2))
    print("LIGHTING READY",out)

if __name__=="__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    run(Path(args[0]).resolve(),"--final" in args)
