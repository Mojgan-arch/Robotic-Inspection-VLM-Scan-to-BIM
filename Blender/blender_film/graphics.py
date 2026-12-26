"""Camera-plane graphics for the archived inspection and IFC comparison."""
import bpy, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def ink(name,rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    emit = tree.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value = (*rgb,1)
    tree.links.new(emit.outputs[0],tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return m

def returns(obj,material,gain):
    # Each archived return is an octahedron of six vertices.
    verts = obj.data.vertices
    xyz = np.empty(3*len(verts),dtype=np.float32)
    verts.foreach_get("co",xyz)
    groups = xyz.reshape(-1,6,3)
    centers = groups.mean(axis=1,keepdims=True)
    groups[:] = centers + gain*(groups-centers)
    verts.foreach_set("co",xyz)
    obj.data.update()
    obj.data.materials[0] = material

class Display:
    def __init__(self,s,view):
        self.s,self.cam,self.view = s,s.camera,view
        self.meta = json.loads(Path(__file__).with_name("evidence.json").read_text())
        self.cache = {}
        self.dark = ink("Navy",(.002,.009,.023))
        self.white = ink("Paper",(2,2,2))
        self.cyan = ink("Turquoise",(.002,1.35,1.55))
        self.font = None
        for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                     "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"):
            if Path(path).exists():
                self.font = bpy.data.fonts.load(path)
                break
        if view=="Inspection":
            for o in list(s.objects):
                if o.type=="FONT":
                    bpy.data.objects.remove(o,do_unlink=True)
            self.solids = [o for o in s.objects if "GlobalId" in o]
            self.cloud = [o for o in s.objects if o.type=="MESH" and o.name.endswith(" points")]
            if len(self.solids)!=11 or len(self.cloud)!=6:
                raise ValueError("Check Stage 7 IFC and point groups")
            return
        self.mount = s.objects["D455 mount"]
        group = bpy.data.collections["06 Recorded evidence"]
        for o in list(group.objects):
            if o.parent==self.cam:
                if o.name.startswith("RGB "):
                    continue
                bpy.data.objects.remove(o,do_unlink=True)
            elif o.name.startswith("Returns "):
                returns(o,self.cyan,1.55 if view=="WholeHall" else 2.25)
        self.rgb = {o.name[-1]:o for o in group.objects if o.parent==self.cam and o.name.startswith("RGB ")}
        if set(self.rgb)!=set("ABC"):
            raise ValueError("Missing packed captures")

    def unit(self,z):
        c = self.cam.data.view_frame(scene=self.s)[0]
        return 2*abs(c.x)/1920*(1 if self.cam.data.type=="ORTHO" else z/abs(c.z))

    def layer(self,key,data,mat):
        o = bpy.data.objects.new(key,data)
        self.s.collection.objects.link(o)
        o.parent = self.cam
        data.materials.append(mat)
        for k in ("shadow","diffuse","glossy","transmission","volume_scatter"):
            setattr(o,"visible_"+k,False)
        self.cache[key] = o
        return o

    def polygon(self,key,points,mat,z=.123):
        u = self.unit(z)
        v = [((x-960)*u,(540-y)*u,-z) for x,y in points]
        if key not in self.cache:
            mesh = bpy.data.meshes.new(key)
            mesh.from_pydata(v,[],[tuple(range(len(v)))])
            self.layer(key,mesh,mat)
        o = self.cache[key]
        for vertex,co in zip(o.data.vertices,v):
            vertex.co = co
        o.data.update()
        o.hide_render = False

    def box(self,key,x,y,w,h,mat,z=.123):
        self.polygon(key,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],mat,z)

    def text(self,key,msg,x,y,height,width,mat=None):
        if key not in self.cache:
            font = bpy.data.curves.new(key,"FONT")
            if self.font:
                font.font = self.font
            self.layer(key,font,mat or self.white)
        o = self.cache[key]
        o.hide_render = False
        o.data.body = msg
        u = self.unit(.108)
        o.location = ((x-960)*u,(540-y)*u,-.108)
        o.scale = (1,1,1)
        self.s.view_layers[0].update()
        xs = [p[0] for p in o.bound_box]
        ys = [p[1] for p in o.bound_box]
        scale = u*min(height/max(.01,max(ys)-min(ys)),width/max(.01,max(xs)-min(xs)))
        o.scale = (scale,)*3

    def card(self,x,y,w,title,detail):
        self.box("Card",x,y,w,144,self.dark)
        self.box("Accent",x+16,y+16,7,112,self.cyan,.117)
        self.text("Heading",title,x+39,y+67,49,w-60)
        self.text("Detail",detail,x+39,y+119,32,w-60)

    def link(self):
        p = world_to_camera_view(self.s,self.cam,self.mount.matrix_world.translation)
        x,y = 1920*p.x,1080*(1-p.y)
        if p.z<=0 or not (0<x<1920 and 0<y<1080):
            raise ValueError("D455 mount outside camera")
        # Route across the space above the pump and down beside the robot.
        elbow = x+76
        self.box("Stem",1482,399,4,36,self.cyan,.115)
        self.box("Across",elbow,431,1486-elbow,4,self.cyan,.115)
        self.box("Down",elbow,431,4,y-429,self.cyan,.115)
        self.box("Pointer",x+27,y-2,53,4,self.cyan,.115)
        self.polygon("Tip",[(x+15,y),(x+34,y-10),(x+34,y+10)],self.cyan,.111)
        for i in range(24):
            self.polygon("Ring"+str(i),[(x+r*math.cos(j*math.pi/12),y+r*math.sin(j*math.pi/12))
                         for r,j in [(11,i),(15,i),(15,i+1),(11,i+1)]],self.cyan,.112)

    def draw(self,frame,label):
        for o in self.cache.values():
            o.hide_render = True
        if self.view=="Inspection":
            self.bim(frame)
            return
        e = next(e for e in reversed(self.meta["events"]) if e["frame"]<=frame)
        scan = next((r for r in self.meta["scans"] if r["start"]<=frame<=r["end"]),None)
        x,y = (1260,30) if label in ("Follow","Turn") else (32,30)
        if self.view=="WholeHall":
            x,y = 1260,720
        action = e["action"].replace("_"," ")
        detail = f"Qwen3-VL   /   {e['id']:02}  {action}"
        if e["outcome"].upper()=="OBSTACLE":
            detail += "  /  OBSTACLE"
        self.card(x,y,624,"VLM",detail)
        if not scan:
            self.box("Sim",32,981,437,68,self.dark)
            self.text("Replay","GO2   /   SIMULATION REPLAY",52,1025,25,398,self.cyan)
            return
        k = scan["letter"]
        self.box("Border",1450,30,440,374,self.cyan,.165)
        self.box("Inset",1455,35,430,364,self.dark,.160)
        rgb = self.rgb[k]
        u = self.unit(.155)
        rgb.location = ((1455-960)*u,(540-355)*u,-.155)
        rgb.scale = (u*430/.24,u*320/.18,u*430/.24)
        self.text("Source","GO2 FRONT CAMERA   /   D455   "+k,1467,387,23,406)
        self.box("Scan",32,970,695,78,self.dark)
        self.text("Points",f"LiDAR   /   SCAN {k}   /   {scan['returns']:,} RETURNS",52,1022,30,654)
        if self.view=="Rear":
            self.link()
        if frame>=1961 and self.meta["state"]=="COMPLETE" and self.meta["identity"]=="TAG_MATCH":
            self.box("Result",1180,921,710,128,self.dark)
            self.text("Status","P-01   /   MISSION COMPLETE",1204,975,34,658,self.cyan)
            self.text("Scope","SIMULATION   /   NO FORMAL APPROVAL",1204,1024,24,657)

    def bim(self,frame):
        i = sum(frame>=f for f in (97,169,265,313))
        detail = ("RGB-D FUSION   /   A + B + C","6 COMPONENT GROUPS","PARAMETRIC FIT",
                  "IFC4   /   11 PRODUCTS","RGB-D FUSION   /   A + B + C")[i]
        self.card(32,30,645,"SCAN TO BIM",detail)
        if i<4:
            note = ("D455   /   16,521 DISPLAYED POINTS","BASE   /   CASING   /   DRIVE   /   COUPLING CANDIDATE   /   CONNECTORS",
                    "11 PUMP SOLIDS   +   5 CONNECTION SOLIDS","6 PROXIES   /   3 FITTINGS   /   2 PIPE SEGMENTS")[i]
            self.text("Note",note,50,1025,29,1810,self.cyan)
            return
        right = self.cam.matrix_world.to_3x3() @ Vector((1,0,0))
        centre = Vector((-.36,.5,.54))
        for sign,group in ((-1,self.cloud),(1,self.solids)):
            for o in group:
                o.animation_data_clear()
                o.hide_render = o.hide_viewport = False
                o.scale = (.59,)*3
                o.location = centre*.41 + sign*1.30*right
        self.box("Shaft",912,537,82,6,self.cyan)
        self.polygon("Head",[(1010,540),(985,524),(985,556)],self.cyan,.115)
        for key,x in (("POINT CLOUD",303),("IFC4 MODEL",1263)):
            self.box(key+" plate",x,883,354,81,self.dark)
            self.text(key,key,x+33,937,32,288)
