"""Read-only replay of one Go2 ZIP with a grid-origin sensitivity study."""
import argparse
import hashlib
import html
import io
import itertools
import json
import zipfile
from pathlib import Path
import numpy as np
from onboard import evaluate, png
from onboard_io import STATIONS, fusion, locate, HERE


from robust import ensemble, passed, measure


def replay(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    out = HERE.parents[4]/"outputs/vlm/onboard_review"/digest
    out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path) as z:
        if z.testzip() or len(set(z.namelist())) != len(z.namelist()):
            raise ValueError("Invalid archive")
        key, = [k for k in z.namelist() if k.split("/")[-1]=="decision.json"]
        prefix = key[:-len("decision.json")]
        def load(name):
            return z.read(prefix+name)
        nested = prefix+"onboard.zip" in z.namelist()
        if nested:
            with zipfile.ZipFile(io.BytesIO(load("onboard.zip"))) as inner:
                if any(inner.read(k)!=load(k) for k in inner.namelist()):
                    raise ValueError("Conflicting copies")
        d = json.loads(load("decision.json"))
        rows = d["frames"]
        if [r["station"] for r in rows] != list(STATIONS):
            raise ValueError("Unexpected stations")
        clouds = []
        for s,r in zip(STATIONS,rows):
            with np.load(io.BytesIO(load(s+".npz")),allow_pickle=False) as a:
                im,cloud,crop,base,cam = locate(a)
                if (str(a["episode"])!=d["episode"] or str(a["station"])!=s
                    or int(a["d455_image_stamp_ns"])!=r["stamp"]
                    or hashlib.sha256(im.tobytes()).hexdigest()!=r["sha"]
                    or not np.allclose(cam,r["camera"]) or not np.allclose(base,r["pedestal"])):
                    raise ValueError("Capture mismatch")
            clouds.append(cloud)
            (out/(s+".png")).write_bytes(png(im))
    if len({r["sha"] for r in rows})!=3 or not rows[0]["stamp"]<rows[1]["stamp"]<rows[2]["stamp"]:
        raise ValueError("Duplicate or unordered images")
    def archived(*args):
        return dict(done=True,done_reason="stop",message=dict(content=json.dumps(d["vlm"])))
    original = evaluate(Path(d["episode"]),[],rows,clouds,archived,robust_mode=d.get("method")=="phase64")
    for k in ("geometry","tag_status","visual_disposition"):
        if original[k]!=d[k]:
            raise ValueError("Replay mismatch: "+k)
    points = np.vstack(clouds)
    views = np.repeat(np.arange(3),list(map(len,clouds)))
    labels = fusion.split(points)[0]
    summary, trials = ensemble(points, views, labels)
    stable = all(p["supported"] and d["vlm"][name]=="VISIBLE" for name,p in summary.items())
    agreement = all(np.linalg.norm(np.subtract(r["pedestal"],rows[0]["pedestal"]))<=.30 for r in rows)
    candidate = stable and agreement and d["tag_status"]=="TAG_MATCH" and d["vlm"]["action"]=="COMPLETE"
    result = dict(sha256=digest, nested_checked=nested, archived=d, summary=summary,
                  all_pass=sum(all(map(passed,t["parts"].values())) for t in trials),
                  retrospective_visual_candidate=candidate, formal_approval=False, trials=trials)
    (out/"audit.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    render(out,result)
    print(out, candidate, result["all_pass"],summary["base"])


def render(out,r):
    d = r["archived"]
    page = """<!doctype html><meta charset=utf-8><title>Go2 | Coverage audit</title>
    <style>body{max-width:1080px;margin:4% auto;font:17px/1.55 system-ui;color:#183346}
    header{background:#11354b;color:white;padding:2em;border-radius:12px}
    td,th{text-align:left;padding:10px;border-bottom:1px solid #ccc}table{width:100%}
    img{width:32%}tr.fail{background:#ffead1}aside{background:#e5f4ef;padding:1em}</style>
    <header>GO2 / ONBOARD D455 / PUMP 01<h1>Visual inspection replay</h1>"""
    page += f"""Archived model: {html.escape(d['vlm']['action'])} &middot; Original system:
    {html.escape(d['visual_disposition'])} &middot; {html.escape(d['tag_status'])}</header>
    <p>Archived VLM response reused. Select an image for full resolution.</p>"""
    for s in STATIONS:
        page += f'<a href="{s}.png"><img alt="{s}" src="{s}.png"></a> '
    page += """<h2>Shared 10 mm cells</h2><table><tr><th>Part<th>Original<th>Centered<th>Median<th>Range<th>Passes"""
    for name,p in r["summary"].items():
        css = "" if passed(p["original"]) else "fail"
        page += f"""<tr class="{css}"><td>{name}<td>{p['original']['shared']:.2%}
        <td>{p['centered']['shared']:.2%}<td>{p['median']:.2%}
        <td>{p['minimum']:.2%} to {p['maximum']:.2%}<td>{p['passes']}/64"""
    page += f"""</table><p>All six passed in {r['all_pass']}/64 grid origins. Minimum 30 cells and 30% shared.</p>
    <aside>Retrospective visual candidate: {r['retrospective_visual_candidate']}. Formal approval pending.
    This post-run sensitivity study preserves the original decision. Grid offsets are correlated trials on the same images.</aside>
    <p><a href="audit.json">Complete numerical audit</a></p>"""
    (out/"index.html").write_text(page,encoding="utf8")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    replay(parser.parse_args().archive)
