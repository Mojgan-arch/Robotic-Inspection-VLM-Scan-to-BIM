"""Lift reviewed image regions into the matching simulated camera cloud."""
import io, json, sys, zipfile
from pathlib import Path
import numpy as np

# Half-open pixel boxes from visual review of this specific run.
BOXES = {
    "A": [(176,90,286,221),(307,154,410,212),(147,279,290,300)],
    "B": [(107,83,225,222),(285,132,437,212),(70,286,255,313)],
    "C": [(114,107,216,220),(283,121,450,205),(42,275,516,306)]}
LABELS = ["pump housing candidate","possible motor housing","shared base"]
RUN = "bypass_20261221_015443/"

def project(points, K):
    x,y,z = points.T.astype(float)
    if not np.isfinite(points).all() or np.any(x<=0):
        raise ValueError("Invalid forward range")
    u = K[2]-K[0]*y/x
    v = K[5]-K[4]*z/x
    return np.floor(np.stack([u,v],1)).astype(int)

def process(a, view, out):
    xyz = a["d455_points"]
    if (str(a["d455_image_encoding"])!="rgb8" or list(a["d455_image_layout"])!=[480,640,1920,0]
        or a["d455_points_stamp_ns"]!=a["d455_image_stamp_ns"] or np.any(a["D"])
        or a["d455_points_frame"]!=a["d455_image_frame"]):
        raise ValueError("Unexpected capture")
    img = a["d455_image"].reshape(480,640,3)
    uv = project(xyz,a["K"])
    u,v = uv.T
    if not ((u>=0)&(u<640)&(v>=0)&(v<480)).all():
        raise ValueError("Outside image")
    colors = img[v,u]
    r,g,b = colors.astype(float).T
    orange = (r>1.3*g)&(g>1.15*b)
    regions, rows = [],[]
    for label,box in enumerate(BOXES[view],1):
        left,top,right,bottom = box
        mask = orange&(u>=left)&(u<right)&(v>=top)&(v<bottom)
        pts = xyz[mask]
        if len(pts)<100:
            raise ValueError("Insufficient support")
        rows.append(np.column_stack((pts,colors[mask],np.full(len(pts),label))))
        regions.append(dict(label=LABELS[label-1],box_xyxy=box,count=len(pts),
                            median_xyz_m=np.median(pts.astype(float),0).round(4).tolist()))
    data = np.vstack(rows)
    header = f"""ply
format ascii 1.0
element vertex {len(data)}
property float x
property float y
property float z
property uchar red
property uchar green
property uchar blue
property uchar label
end_header"""
    np.savetxt(out/f"{view}.ply",data,fmt="%.6f %.6f %.6f %d %d %d %d",header=header,comments="")
    delta = int(a["d455_depth_image_stamp_ns"])-int(a["d455_image_stamp_ns"])
    check = None
    if delta==0:
        depth = a["d455_depth_image"].view("<f4").reshape(480,640)[v,u]
        check = round(float(np.mean(abs(depth-xyz[:,0])<.01)),5)
    return dict(view=view,frame=str(a["d455_points_frame"]),stamp_ns=int(a["d455_points_stamp_ns"]),
                pose_scan_odom_xyz_xyzw=a["d455_points_pose"].tolist(),points=len(xyz),
                depth_delay_ms=delta/1e6,depth_match_fraction=check,regions=regions)

def run(source, out):
    out.mkdir(parents=True,exist_ok=True)
    views = []
    with zipfile.ZipFile(source) as z:
        for i in BOXES:
            key = RUN+"scan_"+i
            with np.load(io.BytesIO(z.read(key+".npz")),allow_pickle=False) as a:
                views.append(process(a,i,out))
            (out/("scan_"+i+".png")).write_bytes(z.read(key+".png"))
    result = dict(run=RUN,asset_prior="Pump 01",identity_verified=False,
        observation="Horizontal pump-like assembly with axial connector and possible motor on a common base",
        method="ChatGPT visual review plus manually specified interior regions and simulated color filter",
        status="candidate evidence only",views=views)
    (out/"evidence.json").write_text(json.dumps(result,indent=2),encoding="utf8")

if __name__=="__main__":
    run(sys.argv[1],Path(sys.argv[2]))

