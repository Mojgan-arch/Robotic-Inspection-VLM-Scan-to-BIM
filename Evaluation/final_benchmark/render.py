"""Offline publication assets with no scripts or external resources."""
import base64,csv,json,zipfile
from html import escape
from pathlib import Path

def chart(title,subtitle,rows,scale,unit,labels):
    height=144+len(rows)*78
    items=[f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}" role="img"><title>{title}</title>',
           '<rect width="100%" height="100%" fill="#f3f6fa" rx="14"/><g font-family="Arial,sans-serif" fill="#132f46">',
           f'<text x="30" y="41" font-weight="bold" font-size="25">{title}</text><text x="30" y="70" font-size="16">{subtitle}</text>']
    colors=["#72879c","#00786e"]
    for j,key in enumerate(labels):
        x=285+240*j
        items.append(f'<rect x="{x}" y="91" width="16" height="12" fill="{colors[j]}"/><text x="{x+25}" y="103" font-size="16">{key}</text>')
    for i,(name,a,b) in enumerate(rows):
        y=131+i*78
        items.append(f'<text x="30" y="{y+25}" font-size="18" font-weight="bold">{name}</text>')
        for j,value in enumerate((a,b)):
            w=530*value/scale
            h=y+26*j
            label=f"{value:.2f} {unit}" if unit else str(value)
            items.append(f'<rect x="285" y="{h}" width="530" height="16" rx="3" fill="#dfe7ef"/><rect x="285" y="{h}" width="{w:.3f}" height="16" rx="3" fill="{colors[j]}"/><text x="925" y="{h+14}" text-anchor="end" font-size="17">{label}</text>')
    return ''.join(items)+'</g></svg>'

def publish(out,m,images):
    g=m["geometry"]
    old,new=g["before"]["all"],g["after"]["all"]
    reduction=m["reduction_percent"]
    a=m["archived"]
    measures=[("Centre RMSE","center_rmse_mm"),("Dimension MAE","dimension_mae_mm")]
    charts={
      "errors":chart("Geometry error after refinement","Hall coordinates · 16 extrusion midpoints and 37 scalar dimensions · lower is better",
        [(label,old[key],new[key]) for label,key in measures],10,"mm",["Original","Refined"]),
      "components":chart("Where the geometry changed","Absolute dimension errors · same captured views and reference · 34 other dimensions unchanged",
        [({"P-01-Tail":"Side pipe length","drive_saddle":"Drive saddle height","casing_foot":"Casing foot height"}[k],v,w) for k,v,w in reversed(m["changes"])],50,"mm",["Original","Refined"]),
      "plates":chart("Plate reading by camera view","Fresh inference · three seeded calls per image · two exact votes required for this view",
        [(f"View {v} / "+(t or "unconfirmed"),3,n) for v,t,n in zip("ABC",m["tags"],m["ocr"])],3,"",["Attempts","Exact P-01 votes"])}
    for key,svg in charts.items():
        (out/(key+".svg")).write_text(svg,encoding="utf8")
    (out/"results.json").write_text(json.dumps(m,indent=2,allow_nan=False),encoding="utf8")
    with (out/"dimensions.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["part","quantity","reference_mm","original_mm","refined_mm","absolute_error_mm"])
        for x,y in zip(g["before_dims"],g["after_dims"]):
            writer.writerow([x["part"],x["dimension"],x["reference_mm"],x["reconstructed_mm"],y["reconstructed_mm"],abs(y["delta_mm"])])
    gallery=''
    for v,image in zip("ABC",images):
        (out/f"view_{v}.png").write_bytes(image)
        gallery+=f'<figure><img alt="Go2 pump view {v}" src="data:image/png;base64,{base64.b64encode(image).decode()}"><figcaption>{v} • {"Preserved" if v=="A" else "After recovery"}</figcaption></figure>'
    summary=f'Built a ROS 2 and Gazebo pipeline that uses a local vision-language model to identify a pump and reconstruct an IFC4 model from three RGB-D and LiDAR views. On one simulated inspection, geometry refinement reduced centre RMSE from {old["center_rmse_mm"]:.2f} to {new["center_rmse_mm"]:.2f} mm across 16 solids.'
    card=f"""# Go2 pump inspection | From RGB-D scans to IFC4

{summary}

**ROS 2 Jazzy · Gazebo · Qwen3-VL 4B · NumPy · IfcOpenShell**

| View A · preserved | View B · resumed | View C · resumed |
|---|---|---|
| ![A](view_A.png) | ![B](view_B.png) | ![C](view_C.png) |

The robot resumed after an odometry interruption. Two camera views confirmed P-01. The inspection combined visual evidence with geometric support for six components. The final model includes the hall shell, pump and adjacent pipe segments. All five internal connections matched the reference as undirected pairs.

![Position and size errors](errors.svg)

Mean absolute dimension error fell by {reduction["dimension_mae_mm"]:.1f}% across 37 measurements. The largest remaining difference was {new["dimension_max_mm"]:.2f} mm in casing foot width.

![Three refined dimensions](components.svg)

![Plate votes](plates.svg)

**Scope.** One simulated episode, refined and evaluated in the same scene. The hall shell supplied registration controls. The model leaves flow unverified. A replay uses the same capture. No independent mission success rate or field accuracy is claimed.

[All 37 measurements](dimensions.csv) · [Machine-readable results](results.json) · [Downloadable offline report](index.html)
"""
    (out/"README.md").write_text(card,encoding="utf8")
    (out/"APPLICATION.md").write_text(f"""# CV bullet

{summary}

## Interview example

When scan odometry interrupted the simulated inspection, I preserved the first view and resumed the mission to acquire two additional views. I used the two confirmed plate readings and verified six components against multi-view geometry. I then separated reconstruction from IFC comparison, replacing inferred support heights with observed edges and locating the pipe bend from its contour. These changes reduced dimension MAE from {old['dimension_mae_mm']:.2f} to {new['dimension_mae_mm']:.2f} mm. An independent scene is the next test.
""",encoding="utf8")
    log=''.join(f'<li>{escape(k)} · {escape(v)}</li>' for k,v in m['runs'].items())
    html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Go2 / P-01 · Benchmark report</title><style>
body{{margin:0 auto;padding:3%;max-width:980px;color:#142f46;font:17px/1.55 system-ui,sans-serif}}
header{{background:#102e43;color:white;padding:4%;border-top:7px solid #39c7ae}}h1{{line-height:1.13;font-size:clamp(28px,4vw,47px);margin:.4em 0}}
section{{display:flex;gap:12px}}figure{{margin:0;flex:1;min-width:0}}img,svg{{width:100%;height:auto;display:block}}figcaption,small{{font-size:14px}}strong{{color:#04796e}}
h2{{margin:1.5em 0 .4em}}code{{overflow-wrap:anywhere}}aside{{padding:16px;background:#fff2da}}svg,section,aside{{break-inside:avoid}}@media print{{body{{font-size:13px}} header{{background:white;color:#142f46}} h2{{break-after:avoid}}}}
</style><header>ROBOTICS / SIMULATION &nbsp; • &nbsp; P-01 &nbsp; / &nbsp; HALL v07<h1>From robot inspection to a measured IFC model</h1>
{summary}</header><h2>01 &nbsp; Evidence from one resumed mission</h2><section>{gallery}</section>
<p>Go2 stopped after an odometry interruption. A recovery sequence preserved A and captured B and C. Local {escape(m["model"])} on an RTX 5060 Laptop GPU returned COMPLETE. Six components had both visual and geometric support.</p>
{charts["plates"]}<p>Two lowercase readings in A failed the strict format check. B and C supplied the two accepted views. The nine calls share three images.</p>
<h2>02 &nbsp; IFC4 accuracy</h2>{charts["errors"]}
<p>Centre RMSE dropped <strong>{reduction["center_rmse_mm"]:.1f}%</strong>. Dimension MAE dropped <strong>{reduction["dimension_mae_mm"]:.1f}%</strong>. Both evaluations use the delivered hall coordinates without refitting. Each solid contributes one axial midpoint. Each measured dimension has equal weight.</p>
{charts["components"]}<p>The side pipe tangent comes from A alone. Three views provided the support edges. Maximum dimension error fell from {old["dimension_max_mm"]:.2f} to {new["dimension_max_mm"]:.2f} mm. The largest remaining error is the casing foot width.</p>
<p>The side and upper ports were {g["after"]["ports"][0]["error_mm"]:.2f} and {g["after"]["ports"][1]["error_mm"]:.2f} mm from reference. All five internal adjacencies matched. Both reconstructed ports have unspecified flow. The upper branch spans an inferred 40 mm gap.</p>
<h2>03 &nbsp; Separate development checks</h2>
<p><strong>{a["correct"]}/{a["calls"]}</strong> exact plate readings across {a["readable"]} readable inputs in an earlier four-asset simulation. The reader accepted {a["accepted"]}/{a["inputs"]} inputs overall. Four partial crops and one wall image yielded no accepted tag.</p>
<p><strong>{a["passed"]}/{a["cases"]}</strong> policy combinations matched the expected action. The checks reused observations. They cover {a["actions"]["TAG_MATCH"]} matches, {a["actions"]["OTHER_ASSET"]} wrong assets, {a["actions"]["REINSPECT"]} requests for more evidence and {a["actions"]["HUMAN_REVIEW"]} referrals.</p>
<p>In an earlier prompt ablation, image only, memory, reasoning and both interventions each matched 2 of 4 stage labels. This small test found no improvement in exact stage agreement.</p>
<aside><b>Limits of the evidence</b><br>One simulation informed both refinement and evaluation. Wall and floor controls came from the hall reference. The east-wall band had a P95 residual of {m["east_p95_mm"]:.1f} mm. The asset scores do not establish whole-building accuracy. Independent scenes, blind annotations and repeated full missions remain open.</aside>
<h2>04 &nbsp; Reproducibility</h2><p>Fresh and recorded inference paths yielded identical 37 dimensions and aggregate IFC metrics. All listed builds use the same capture. A recorded-mode HTML encoding failure was fixed and rerun.</p><ul>{log}</ul>
<small>Capture SHA-256 <code>{m["capture"]}</code><br>Fresh IFC SHA-256 <code>{g["after"]["sha256"]["P01.ifc"]}</code></small></html>'''
    (out/"index.html").write_text(html,encoding="utf8")
    files=["index.html","README.md","APPLICATION.md","results.json","dimensions.csv"]+[f"{k}.svg" for k in charts]+[f"view_{v}.png" for v in "ABC"]
    with zipfile.ZipFile(out/"P01_portfolio.zip","w",zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(out/name,name)
    with zipfile.ZipFile(out/"P01_portfolio.zip") as z:
        if z.testzip() is not None:
            raise ValueError("Invalid portfolio archive")
