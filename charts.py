"""Build the three GitHub charts from the archived, read-only run."""
from pathlib import Path
import csv, json, statistics, math
from xml.sax.saxutils import escape

root = Path(__file__).resolve().parent
def read(path):
    return json.loads((root/path).read_bytes())

def chart(path,title,subtitle,rows,scale,unit):
    h = 132+len(rows)*62
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{h}" viewBox="0 0 1040 {h}" font-family="Arial,sans-serif"><rect width="1040" height="{h}" rx="16" fill="#102535"/>']
    def text(x,y,msg,size=20,color="#f1fafb"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(msg)}</text>')
    text(32,44,title,29)
    text(32,80,subtitle,19,"#a9c5d3")
    for i,(label,value,detail,highlight) in enumerate(rows):
        y = 113+i*62
        text(32,y+21,label)
        w = 470*value/scale
        color = "#47dfcb" if highlight else "#ffac63"
        out.append(f'<rect x="272" y="{y}" width="470" height="24" rx="4" fill="#26465b"/><rect x="272" y="{y}" width="{w:.3f}" height="24" rx="3" fill="{color}"/>')
        text(763,y+21,unit(value),21,color)
        text(889,y+21,detail,17)
    (root/path).write_text("".join(out)+"</svg>",encoding="utf8")

def build():
    meta = read("Simulation Blender/blender_film/evidence.json")
    scans = meta["scans"]
    assert len(meta["events"])==44 and len(scans)==3
    chart("Robotics/returns.svg","LiDAR returns at the inspection stops","Velodyne   /   8 m range   /   common scale from 0 to 7,000 returns",
          [(s["letter"]+("    Original" if i==0 else "    Resumed"),s["returns"],"returns",True) for i,s in enumerate(scans)],7000,lambda x:f"{x:,}")
    result = read("Evaluation/results.json")
    frames = read("VLM/inspection.json")["frames"]
    votes = [sum(t["tag"]=="P-01" for t in f["trials"]) for f in frames]
    assert votes==result["ocr"] and [f["tag"] for f in frames]==result["tags"]
    chart("VLM/votes.svg","Which views identify P-01?","Qwen3-VL 4B   /   three trials per image   /   two matching reads required, conflicts veto acceptance",
          [("View "+f["station"][-1],n,"Accepted" if f["tag"] else "Abstained",bool(f["tag"])) for n,f in zip(votes,frames)],3,lambda x:f"{x} / 3")
    with (root/"Evaluation/dimensions.csv").open() as file:
        dims = list(csv.DictReader(file))
    assert len(dims)==37
    rows = []
    for key,label,detail in [("center_rmse_mm","Centre RMSE","16 solids"),("dimension_mae_mm","Dimension MAE","37 sizes")]:
        for phase,col in [("before","original_mm"),("after","refined_mm")]:
            val = result["geometry"][phase]["all"][key]
            if col and key=="dimension_mae_mm":
                mae = statistics.mean(abs(float(d[col])-float(d["reference_mm"])) for d in dims)
                assert math.isclose(val,mae)
            rows.append((label,val,phase.capitalize(),phase=="after"))
    chart("Evaluation/errors.svg","Geometry refinement","Absolute errors in millimetres   /   lower is better   /   same simulated episode and reference",rows,10,lambda x:f"{x:.2f} mm")
    print("Validated 44 decisions, three views and 37 paired dimensions.")

if __name__=="__main__":
    build()
