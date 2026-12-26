"""Standalone evidence table for a local IFC pair."""
def render(rows,dims,stats):
    total=stats['all']
    out=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>P-01 · IFC comparison</title><style>
body{background:#f4f6f7;color:#142e40;font:16px/1.5 system-ui;margin:auto;max-width:1060px;padding:4%}
header{background:#112e43;color:white;padding:28px;border-top:6px solid #22c5ae}h1{margin:.25em 0;line-height:1.15}
section{display:flex;flex-wrap:wrap;gap:24px}strong{display:block;font-size:1.7em;color:#69ebce}
table{width:100%;border-collapse:collapse;background:white;font-variant-numeric:tabular-nums}
td,th{padding:9px;text-align:right;border-bottom:1px solid #dae2e6}td:first-child,th:first-child{text-align:left}
details{margin:18px 0}summary{cursor:pointer;font-weight:bold}i{display:inline-block;background:#dc7339;height:10px}
article{overflow:auto}code{overflow-wrap:anywhere}small{color:#425967}</style>
<header>P-01 &nbsp; / &nbsp; HALL v07 &nbsp; / &nbsp; SIMULATED INSPECTION<h1>Reconstructed vs reference IFC</h1><section>''',
    f'<div><strong>{total["center_rmse_mm"]:.2f} mm</strong>Centre RMSE · 16 solids</div><div><strong>{total["dimension_mae_mm"]:.2f} mm</strong>Dimension MAE · 37 values</div><div><strong>{len(stats["matched"])} / {len(stats["matched"])+len(stats["missing"])}</strong>Matched internal links</div></section></header>',
    '<p>Hall coordinates as delivered, without refitting. Component centres are extrusion midpoints. The comparison covers eleven pump solids and five adjacent pipe objects. Downstream routing is outside scope.</p>',
    '<h2>Review priorities</h2><p>Inspect the side run at the elbow from another angle. Check the estimated support heights against the hidden contact planes. Check the upper stub where the flange obscures the pipe.</p>',
    '<article><table><tr><th>Solid</th><th>Centre error (mm)</th><th>Largest dimension error (mm)</th><th>Absolute error</th></tr>']
    for r in sorted(rows,key=lambda r:-r["max_dimension_mm"]):
        x=r["max_dimension_mm"]
        out.append(f'<tr><td>{r["part"]}</td><td>{r["center_mm"]:.2f}</td><td>{x:.2f}</td><td><i style="width:{x/total["dimension_max_mm"]*100 if total["dimension_max_mm"] else 0:.2f}%"></i></td></tr>')
    out.append('</table></article><h2>Pump interfaces</h2>')
    for p in stats["ports"]:
        out.append(f'<p>{p["name"]} · {p["error_mm"]:.2f} mm separation · reference {p["reference_flow"]} · reconstruction {p["reconstructed_flow"]}</p>')
    out.append(f'<p>Missing links {len(stats["missing"])} · Extra links {len(stats["extra"])}. Connectivity is undirected. No operational flow was inferred.</p>')
    out.append('<details open><summary>All dimensions in mm · signed difference = reconstructed − reference</summary><article><table><tr><th>Solid</th><th>Measure</th><th>Reference</th><th>Reconstructed</th><th>Difference</th></tr>')
    for d in dims:
        out.append(f'<tr><td>{d["part"]}</td><td>{d["dimension"]}</td><td>{d["reference_mm"]:.2f}</td><td>{d["reconstructed_mm"]:.2f}</td><td>{d["delta_mm"]:+.2f}</td></tr>')
    out.append('</table></article></details><small>Single resumed simulation. The same hall shell supplied registration controls. No fabrication tolerance or independent field accuracy is claimed.</small>')
    for key,value in stats["sha256"].items():
        out.append(f'<p>{key} · <code>{value}</code></p>')
    return ''.join(out)+'</html>'
