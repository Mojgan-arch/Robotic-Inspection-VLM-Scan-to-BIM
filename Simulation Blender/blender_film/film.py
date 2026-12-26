"""Stage 8. Standard Python orchestrates Blender and FFmpeg."""
from pathlib import Path
import hashlib, json, os, shutil, struct, subprocess, sys

ROOT = Path(__file__).resolve().parent
FPS = 24
# Camera, first recorded frame, number of frames, editorial label
CUTS = [
    ("WholeHall",1,96,"Establish"),
    ("Rear",144,120,"Follow"),
    ("WholeHall",700,96,"Route"),
    ("Rear",900,120,"Turn"),
    ("Rear",1508,96,"Approach"),
    ("Rear",1604,72,"A"),
    ("WholeHall",1730,72,"B"),
    ("Rear",1901,96,"C"),
    ("Inspection",1,384,"Reconstruction"),
]

def timeline():
    rows = []
    for camera,start,count,label in CUTS:
        for i in range(count):
            u = i/(count-1)
            rows.append((len(rows)+1,camera,start+i,label,u*u*(3-2*u)))
    return rows

def select_sources(base):
    def latest(pattern,names):
        dirs = [p for p in base.glob(pattern) if all((p/n).is_file() for n in names)]
        if not dirs:
            raise SystemExit(f"Missing {names} under {base}/{pattern}")
        return max(dirs,key=lambda p:(p/names[0]).stat().st_mtime_ns)
    pair = latest("06_evidence/Replay_*",["Rear_VLM.blend","WholeHall_VLM.blend"])
    bim = latest("07_scan_to_bim/BIM_*",["P01_Reconstruction.blend"])
    return {"Rear":pair/"Rear_VLM.blend","WholeHall":pair/"WholeHall_VLM.blend",
            "Inspection":bim/"P01_Reconstruction.blend"}

def valid(path,width):
    if not path.is_file() or path.stat().st_size<45:
        return False
    with path.open("rb") as file:
        header = file.read(24)
        file.seek(-12,2)
        return (header[:8]==bytes.fromhex("89504e470d0a1a0a") and
                struct.unpack(">II",header[16:])==(width,width*9//16) and
                file.read()==bytes.fromhex("0000000049454e44ae426082"))

def encode(out,count,width):
    for i in range(1,count+1):
        if not valid(out/f"{i:04}.png",width):
            raise ValueError(f"Missing or incomplete frame {i}")
    for name,crf,scale in [("P01_Master",16,1),("P01_GitHub",21,min(1,1280/width))]:
        temp = out/(name+".tmp.mp4")
        subprocess.run(["ffmpeg","-v","error","-xerror","-y","-framerate","24","-start_number","1",
            "-i",str(out/"%04d.png"),"-frames:v",str(count),"-vf",
            f"scale={int(width*scale)}:-2:flags=lanczos:out_color_matrix=bt709",
            "-c:v","libx264","-preset","medium","-crf",str(crf),"-pix_fmt","yuv420p",
            "-colorspace","bt709","-movflags","+faststart",str(temp)],check=True)
        info = json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
            "-show_streams","-of","json",str(temp)]))["streams"][0]
        if (info["codec_name"],info["width"],info["height"],info["avg_frame_rate"],int(info["nb_frames"])) != (
                "h264",int(width*scale),int(width*scale)*9//16,"24/1",count):
            raise RuntimeError(info)
        temp.replace(out/(name+".mp4"))

def main(mode):
    if mode not in ("preview","final"):
        raise SystemExit("Use preview or final")
    sources = select_sources(ROOT.parent)
    for tool in ["blender"]+([] if mode=="preview" else ["ffmpeg","ffprobe"]):
        if not shutil.which(tool):
            raise SystemExit("Missing executable on PATH: "+tool)
    if mode=="final" and "libx264 " not in subprocess.check_output(["ffmpeg","-hide_banner","-encoders"],text=True):
        raise SystemExit("FFmpeg needs libx264")
    width,samples = (960,8) if mode=="preview" else (1920,96)
    rows = timeline()
    if mode=="preview":
        rows = [r for r in rows if r[0] in (48,144,370,505,553,579,651,713,747,816,903,1013,1060,1093,1152)]
    digest = hashlib.sha256()

    for path in [ROOT/"film.py",ROOT/"render.py",*sources.values()]:
        print(path,flush=True)
        with path.open("rb") as f:
            for chunk in iter(lambda:f.read(1048576),b""):
                digest.update(chunk)

    for asset in ("layout.py","graphics.py","evidence.json"):
        digest.update((ROOT/asset).read_bytes())
    out = ROOT/(mode+"_"+digest.hexdigest()[:12])
    out.mkdir(exist_ok=True)
    job = dict(width=width,samples=samples,rows=rows,sources={k:str(v) for k,v in sources.items()})
    manifest = out/"edit.json"
    manifest.write_text(json.dumps(job,indent=2))
    print("OUTPUT",out,flush=True)
    if any(not valid(out/f"{r[0]:04}.png",width) for r in rows):
        subprocess.run(["blender","-b","--factory-startup","--python-exit-code","1","-P",
                        str(ROOT/"render.py"),"--",str(manifest)],check=True)
    if not all(valid(out/f"{r[0]:04}.png",width) for r in rows):
        raise RuntimeError("Incomplete render")
    if mode=="final":
        encode(out,len(rows),width)
    print("FILM READY",out)

if __name__=="__main__":
    main(sys.argv[1] if len(sys.argv)==2 else "preview")



