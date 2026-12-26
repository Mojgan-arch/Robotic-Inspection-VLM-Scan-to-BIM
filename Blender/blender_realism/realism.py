"""Stage 3.1 presentation pass for the original Stage 3 file."""
import json, sys, tempfile
from pathlib import Path

# Linear reflectance, roughness, metallic, clear coat weight.
SURFACE = {
    "Shell": ((.39,.435,.49),.30,.23,.24),
    "Alloy": ((.33,.38,.43),.235,.89,.06),
    "Graphite": ((.046,.058,.072),.29,.74,.1),
    "Rubber": ((.012,.013,.016),.77,0,0),
    "Floor": ((.19,.205,.215),.48,0,.045),
    "Wall": ((.48,.475,.45),.81,0,0),
    "Steel": ((.052,.101,.142),.37,.32,.13),
    "Pump": ((.68,.125,.012),.32,.14,.29),
    "Valve": ((.53,.022,.008),.31,.1,.24),
    "Tank": ((.016,.205,.185),.36,.14,.19),
    "Pipe": ((.041,.17,.31),.29,.23,.23),
    "Zinc": ((.32,.38,.43),.32,.8,.03),
    "Caution": ((.89,.38,.008),.35,.1,.2)}
VIEWS = {"Go2 portrait":"Go2","Pump detail":"Pump01","Hall interior":"Hall"}

def region(x,y,z):
    for center in (4.5,11.5,18.5,25.5):
        if abs(x-center)<=1.301 and abs(y-8)<=.501:
            if z<=.16001:
                return 1
            if center-.38 < x < center-.06 and (y-8)**2+(z-.8)**2 < .13**2:
                return 2
    return 0

def watts(name):
    if name.startswith("Bay "):
        x,y = map(int,name[4:].split("-"))
        return {4:380,10:600,16:420}[y]*(1 if x in (4,18) else .76)
    return {"Key":38,"Rim":50,"Pump softbox":160,"Pump edge":290}[name]

def shader(mat,name):
    color,r,m,coat = SURFACE[name]
    mat.diffuse_color = (*color,1)
    tree = mat.node_tree
    def node(t):
        return next(n for n in tree.nodes if n.type==t)
    def create(kind,x,y):
        n = tree.nodes.new("ShaderNode"+kind)
        n.location = (x,y)
        return n
    link = tree.links.new
    bs = node("BSDF_PRINCIPLED")
    bs.inputs["Metallic"].default_value = m
    bs.inputs["Coat Weight"].default_value = coat
    bs.inputs["Coat Roughness"].default_value = .22
    ramp = node("VALTORGB").color_ramp
    delta = {"Floor":.16,"Wall":.065}.get(name,.043)
    for e,k in zip(ramp.elements,(-1,1)):
        e.color = (*(v*(1+k*delta) for v in color),1)
    remap = next(n for n in tree.nodes if n.bl_idname=="ShaderNodeMapRange")
    remap.inputs["To Min"].default_value = r-.085
    remap.inputs["To Max"].default_value = r+.085
    coord = node("TEX_COORD").outputs["Object"]
    bump = node("BUMP")
    if name=="Floor":
        # Metric slab grooves on horizontal faces only.
        sep = create("SeparateXYZ",-1600,-650)
        link(coord,sep.inputs[0])
        def op(kind,a,b,x,y):
            n = create("Math",x,y)
            n.operation = kind
            link(a,n.inputs[0])
            if isinstance(b,float):
                n.inputs[1].default_value = b
            else:
                link(b,n.inputs[1])
            return n.outputs[0]
        axes = [op("PINGPONG",sep.outputs[i],1.5,-1370,-500-190*i) for i in range(2)]
        distance = op("MINIMUM",*axes,-1150,-600)
        groove = create("MapRange",-930,-620)
        groove.clamp = True
        groove.inputs["From Max"].default_value = .005
        link(distance,groove.inputs["Value"])
        joint = create("Bump",-600,-640)
        joint.inputs["Distance"].default_value = .002
        joint.inputs["Strength"].default_value = .55
        link(groove.outputs[0],joint.inputs["Height"])
        link(bump.outputs["Normal"],joint.inputs["Normal"])
        link(joint.outputs[0],bs.inputs["Normal"])
    elif name not in ("Wall","Rubber"):
        vector = create("VectorMath",-1380,-570)
        vector.operation = "MULTIPLY"
        vector.inputs[1].default_value = (7,260,490)
        link(coord,vector.inputs[0])
        noise = create("TexNoise",-1110,-570)
        noise.inputs["Scale"].default_value = 1
        noise.inputs["Detail"].default_value = 2
        link(vector.outputs[0],noise.inputs["Vector"])
        wear = create("MapRange",-860,-580)
        wear.clamp = True
        for key,value in zip(("From Min","From Max","To Min","To Max"),(.65,.78,0,.16)):
            wear.inputs[key].default_value = value
        link(noise.outputs["Fac"],wear.inputs["Value"])
        add = create("Math",-300,100)
        add.operation = "ADD"
        link(remap.outputs[0],add.inputs[0])
        link(wear.outputs[0],add.inputs[1])
        link(add.outputs[0],bs.inputs["Roughness"])
        if name in ("Pump","Steel","Pipe","Zinc"):
            edge = create("Bevel",-200,-520)
            edge.samples = 3
            edge.inputs["Radius"].default_value = .003
            link(bump.outputs[0],edge.inputs["Normal"])
            link(edge.outputs[0],bs.inputs["Normal"])

def apply(scene):
    import bpy
    mats = {name:bpy.data.materials["03 "+name] for name in SURFACE}
    for name,mat in mats.items():
        shader(mat,name)
    pump = scene.objects["building_part17"].data
    if len(pump.materials)!=1:
        raise ValueError("Expected Stage 3 pump")
    pump.materials.append(mats["Steel"])
    pump.materials.append(mats["Alloy"])
    counts = [0,0,0]
    for face in pump.polygons:
        i = region(*face.center)
        face.material_index = i
        counts[i]+=1
    if not all(counts):
        raise ValueError(counts)
    lights = {}
    for lamp in bpy.data.collections["03 Studio"].objects:
        if lamp.type=="LIGHT":
            power = watts(lamp.name)
            lamp.data.energy = power
            lights[lamp.name] = power
            if lamp.name.startswith("Bay "):
                lamp.data.size_y = .74
                lamp.data.color = (.79,.89,1) if lamp.name.endswith("-16") else (1,.935,.84)
    if len(lights)!=16:
        raise ValueError("Missing lights")
    bg = next(n for n in scene.world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Strength"].default_value = .085
    scene.view_settings.exposure = -.32
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except (TypeError,ValueError):
        print("Keeping existing AgX look")
    return dict(pump_faces=counts,watts=lights,look=scene.view_settings.look)

def main(path,final):
    import bpy
    if not bpy.app.background or path.name!="Hall_Go2_Lit.blend":
        raise ValueError("Use Stage 3 in background mode")
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    poses = {o.name:o.matrix_world.copy() for o in scene.objects}
    report = apply(scene)
    bpy.context.view_layer.update()
    if any(scene.objects[k].matrix_world!=v for k,v in poses.items()):
        raise RuntimeError("Scene moved")
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 128 if final else 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = (1920,1080) if final else (960,540)
    scene.render.resolution_percentage = 100
    out = Path(tempfile.mkdtemp(prefix="Realism_",dir=Path(__file__).resolve().parent))
    print("OUTPUT",out,flush=True)
    scene.camera = scene.objects["Go2 portrait"]
    scene.render.filepath = "//Go2.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Hall_Go2_Realism.blend"))
    for name,stem in VIEWS.items():
        scene.camera = scene.objects[name]
        dest = out/(stem+".png")
        scene.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
        if not dest.is_file():
            raise RuntimeError(stem)
    report.update(source=str(path),samples=scene.cycles.samples,transforms=len(poses),materials=SURFACE)
    (out/"realism.json").write_text(json.dumps(report,indent=2))
    print("REALISM READY",out)

if __name__=="__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    main(Path(args[0]).resolve(),"--final" in args)
