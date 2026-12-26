"""Portable HTML and verified deliverables."""
import base64, json, zipfile
from html import escape
from pathlib import Path

def package(run,status,result,episode):
    files=["inspection.json"]
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>P-01 · Inspection and BIM</title><style>
body{font:16px/1.5 system-ui;color:#183345;background:#f2f6f7;max-width:1080px;margin:auto;padding:3%}
header{background:#102839;color:white;padding:28px;border-top:6px solid #21bca7}
h1{margin:.25em 0}section{display:flex;flex-wrap:wrap;gap:12px}figure,article{margin:0;flex:1;min-width:190px;background:white;padding:12px}
img{width:100%}strong{font-size:26px;color:#08776c;display:block}table{width:100%;background:white;border-collapse:collapse}
td,th{text-align:left;padding:9px;border-bottom:1px solid #dae2e6}a{color:#006d71;font-weight:bold}code{overflow-wrap:anywhere}
</style><header>GO2 &nbsp; / &nbsp; HALL v07 &nbsp; / &nbsp; SIMULATION
<h1>P-01 · Inspection and BIM</h1>''',status["state"],' · ',escape(result["model"]),' · ',
    'Fresh laptop inference' if status['mode']=='fresh' else 'Recorded onboard decision',
    '</header><p>Resumed mission · A preserved, B and C acquired after recovery. Visual coverage only. No engineering approval.</p><section>']
    for v in "ABC":
        page.append(f'<figure><b>View {v}</b>')
        for suffix in (".png","_plate.png"):
            data=(run/episode/("scan_"+v+suffix)).read_bytes()
            page.append(f'<img alt="View {v}" src="data:image/png;base64,{base64.b64encode(data).decode()}">')
        row=next(r for r in result["frames"] if r.get("station",r.get("label"))=="scan_"+v)
        page.append('<figcaption>Accepted tag - '+escape(row["tag"] or "Unconfirmed")+'</figcaption></figure>')
    page.extend(['</section><h2>Inspection · ',escape(result['tag_status']),'</h2><p>',escape(result['vlm']['reason']),
                 '</p><table><tr><th>Component</th><th>VLM</th><th>Geometric support</th></tr>'])
    for k,row in result["support"].items():
        page.append(f'<tr><td>{escape(k)}</td><td>{escape(result["vlm"][k])}</td><td>{row["supported"]}</td></tr>')
    page.append('</table>')
    if status["state"]=="FINISHED":
        folder=run/"outputs/evaluation/geometry_refinement"
        scores=json.loads((folder/"comparison.json").read_bytes())["after"]
        files+=["P01.ifc","outputs/scan_to_bim/global_registration/plan.svg",
                "outputs/scan_to_bim/global_registration/transform.json"]
        for sub in ("scan_to_bim/geometry_refinement","evaluation/geometry_refinement"):
            files.extend(p.relative_to(run).as_posix() for p in (run/"outputs"/sub).iterdir() if p.is_file())
        page.append('<h2>IFC4 · Registered and refined</h2><section>')
        for label,value in [('Centre RMSE · 16 solids',f'{scores["all"]["center_rmse_mm"]:.2f} mm'),
                            ('Dimension MAE · 37 values',f'{scores["all"]["dimension_mae_mm"]:.2f} mm'),
                            ('Internal links matched',str(len(scores["matched"]))+' / '+str(len(scores["matched"])+len(scores["missing"])))]:
            page.append(f'<article>{label}<strong>{value}</strong></article>')
        page.append('''</section><p><a href="P01.ifc">Final IFC</a> · <a href="outputs/evaluation/geometry_refinement/index.html">Detailed comparison</a> · <a href="outputs/scan_to_bim/global_registration/plan.svg">Hall plan</a> · <a href="outputs/scan_to_bim/geometry_refinement/sections.svg">Pipe sections</a></p>
        <p>Same-scene comparison. Hall walls and floor provide control surfaces. Only the pump and adjacent branches were reconstructed. The side tangent relies on A alone. Upper pipe continuity across the 40 mm gap is inferred. Flow remains unverified.</p>''')
    else:
        page.append('<p>Review the evidence before reconstruction. No IFC released.</p>')
    page.append('<p>Input SHA-256 <code>'+status["archive_sha256"]+'</code></p></html>')
    (run/"index.html").write_text(''.join(page),encoding="utf8")
    bundle=run/"delivery.zip"
    with zipfile.ZipFile(bundle,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("status.json",json.dumps(status,indent=2))
        for name in files+["index.html"]:
            z.write(run/name,name)
    with zipfile.ZipFile(bundle) as z:
        if z.testzip() is not None:
            raise ValueError("Delivery integrity failure")
