# Offline replay and chart generation

[Project](README.md) · [Evidence](Evaluation/results.json) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](FILE_INDEX.md)

Check the figures against the archived episode. The 37 paired sizes give 2.84 mm refined mean absolute error. Rebuilding the IFC uses recorded decisions. Repeat with independent episodes before generalising.

From the repository root, install [the offline dependencies](requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## build

The project defines the procedure below. It uses Python standard library for supporting operations.

~~~python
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
~~~

## chart

The project defines the procedure below. It uses Python SVG for supporting operations.

~~~python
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
~~~

## prepare

The project defines the procedure below. It uses Python shutil for supporting operations.

~~~python
def prepare():
    build = ROOT / ".work"
    build.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=build))
    src = work / "src/scan_bim"
    shutil.copytree(ROOT/"Simulation Rviz_Gazebo/hall",src)
    for group in ("Scan-to-BIM","VLM","Evaluation","Simulation Blender","Simulation Rviz_Gazebo","Robotics"):
        for module in (ROOT/group).iterdir():
            if module.is_dir() and module.name not in ("scan_bim_bringup","hall","__pycache__"):
                shutil.copytree(module,src/module.name)
    shutil.copytree(ROOT/"Robotics/scan_bim_bringup",work/"ros2_ws/src/scan_bim_bringup")
    ref = work/"industrial_environment/reference_ifc"
    ref.mkdir(parents=True)
    shutil.copyfile(ROOT/"Simulation Rviz_Gazebo/hall_v07.ifc",ref/"hall_v07.ifc")
    return work
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Offline replay and chart generation | [Source](charts.py#L27-L51) | charts.py | build | 27–51 | Python standard library |
| Linear bar scaling | [Source](charts.py#L10-L25) | charts.py | chart | 10–25 | Python SVG |
| Input staging | [Source](replay.py#L7-L21) | replay.py | prepare | 7–21 | Python shutil |

