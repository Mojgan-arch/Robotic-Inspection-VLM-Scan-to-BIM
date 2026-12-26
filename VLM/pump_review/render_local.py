"""Render raw model proposals, without manual edits."""
import base64, html, json
from pathlib import Path

def report(root):
    out = root/"qwen3_vl"
    doc = json.loads((out/"detections.json").read_text())
    esc = html.escape
    page = """<!doctype html><meta charset=utf-8><title>Local vision inspection</title>
<style>body{background:#101820;color:#eef6fa;font:16px/1.5 system-ui;max-width:1080px;margin:4% auto;padding:1em}
section{display:grid;grid-template-columns:58% auto;gap:24px;margin:36px 0;border-top:1px solid #526275;padding-top:24px}
svg{width:100%}button{background:#213644;color:white;padding:10px;border:none;cursor:pointer}
h2{margin:0}small{color:#8eddd5}@media(max-width:750px){section{display:block}}</style>
<small>GO2 / LOCAL VISION</small><h1>Equipment inspection</h1>
<p>Model proposals only. Boxes and component identities require review.</p>
<button onclick="document.querySelectorAll('g').forEach(g=>g.style.display=g.style.display?'':'none')">Toggle boxes</button> """
    page += esc(doc["model"])
    for view,res in doc["views"].items():
        src = base64.b64encode((root/f"scan_{view}.png").read_bytes()).decode()
        page += f'<section><svg viewBox="0 0 640 480"><image width="640" height="480" href="data:image/png;base64,{src}"/>'
        detail = f'<div><small>VIEW {view}</small><h2>{esc(res["machine"])}</h2>{esc(res["evidence"])}'
        for i,p in enumerate(res["parts"]):
            x,y,X,Y = [n*s for n,s in zip(p["bbox_2d"],(.64,.48,.64,.48))]
            c = ["#55fff0","#ffce61","#f697fc","#ace66e","#98baff","#ff9988","#ffffff"][i%7]
            page += f'<g><rect x="{x}" y="{y}" width="{X-x}" height="{Y-y}" stroke="{c}" stroke-width="2" fill="none"/><rect x="{x}" y="{y}" width="19" height="20" fill="{c}"/><text x="{x+4}" y="{y+16}">{i+1}</text></g>'
            detail += f'<p><b style="color:{c}">{i+1}. {esc(p["name"])}</b><br>{esc(p["evidence"])}</p>'
        page += '</svg>'+detail+'</div></section>'
    (out/"report.html").write_text(page,encoding="utf8")

if __name__=="__main__":
    report(Path("outputs/vlm/mission01"))

