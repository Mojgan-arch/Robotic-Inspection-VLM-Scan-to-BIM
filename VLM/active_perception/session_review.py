"""Read all eight views and request a new advisory mission decision."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import numpy as np
from acquire import isolate, search, read, serve, png, OUT
from finalize import decide, linked


def pairs(tags):
    if len(tags) != 8:
        raise ValueError("Expected eight observations")
    votes = list(zip(tags[::2], tags[1::2]))
    if any(a and b and a != b for a,b in votes):
        return "HUMAN_REVIEW"
    if None in tags:
        return "REINSPECT"
    if len(set(tags)) != 4:
        return "HUMAN_REVIEW"
    return "TAG_MATCH" if "P-01" in tags else "REINSPECT"


def assess(path, reader=read):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    folder = OUT / digest
    folder.mkdir(exist_ok=True, parents=True)
    with np.load(path,allow_pickle=False) as data:
        frames = {f"view{i}":data[f"view{i}"] for i in range(8)}
    if len({hashlib.sha256(a.tobytes()).digest() for a in frames.values()}) != 8:
        raise ValueError("Duplicate images")
    crops = {k:isolate(a) for k,a in frames.items()}
    for key,a in frames.items():
        (folder/f"{key}.png").write_bytes(png(a))
    cache = {}
    def transcribe(crop):
        if crop is None:
            return dict(tag=None,raw="UNAVAILABLE")
        if crop not in cache:
            cache[crop] = reader(crop)
        return cache[crop]
    candidate = search(frames,transcribe)
    rows = {k:transcribe(c) for k,c in crops.items()}
    tags = [r["tag"] for r in rows.values()]
    status = pairs(tags)
    if status != "TAG_MATCH":
        candidate["action"] = status
    (folder/"candidate.json").write_text(json.dumps(candidate,indent=2))
    (folder/"all_views.json").write_text(json.dumps(rows,indent=2))
    images, context, binding = decide.fuse()
    accepted = linked(folder, decide.v.V/"verification/evidence")
    context["additional_capture"] = dict(archive=digest, readings=tags,
        pairs="Adjacent pairs from four stationary camera pairs in a later tagged Gazebo scene.",
        link_approved=accepted, result=candidate["action"],
        scope="New tags were added after A B C. Match alone does not establish historical continuity.")
    for key,crop in crops.items():
        if rows[key]["tag"] == "P-01" and len(images)<5:
            images.append(base64.b64encode(crop).decode())
    context["image_order"] = "Original A B C followed by up to two new target tag crops."
    result = decide.generate(images,context)
    if candidate["action"] == "HUMAN_REVIEW":
        result["final"] = "HUMAN_REVIEW"
    elif result["final"] == "COMPLETE" and (not accepted or candidate["action"] != "TAG_MATCH"):
        result["final"] = "HUMAN_REVIEW"
    if decide.fuse()[2] != binding or decide.fuse()[1]["ledger"] != context["ledger"]:
        raise ValueError("Changed evidence")
    result.update(binding=binding,episode=decide.v.RUN)
    (folder/"decision.json").write_text(json.dumps(result,indent=2))
    render(folder, rows, result)
    print(tags, result["vlm"], result["final"], flush=True)


def render(folder, rows, result):
    esc = html.escape
    a = result["vlm"]
    extra = result["context"]["additional_capture"]
    page = """<!doctype html><meta charset=utf-8><title>Gazebo | Plate review</title>
    <style>body{font:17px/1.5 system-ui;color:#123046;max-width:1100px;margin:3% auto;padding:2%}
    header{background:#11354b;color:white;padding:2em;border-radius:14px}
    main{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px}
    article{background:#eaf3f4;padding:12px}img{width:100%}b{color:#087363}</style>
    <header>GAZEBO / FIXED OBSERVERS / PUMP 01"""
    page += f"""<h1>{extra['result']} &middot; {result['final']}</h1>
    Model proposal: {a['action']}<p>{esc(a['reason'])}</p>{esc(a['next_step'])}</header>
    <p>Historical link approved: {extra['link_approved']} &middot; Pending component reviews:
    {len(result['context']['ledger']['pending'])}. Select any frame for full resolution.</p><main>"""
    for key,r in rows.items():
        page += f'<article><a href="{key}.png"><img alt="{key}" src="{key}.png"></a>{key} &nbsp; <b>{esc(r["raw"])}</b></article>'
    page += '</main><p><a href="decision.json">Decision</a> | <a href="all_views.json">Transcriptions</a></p>'
    (folder/"index.html").write_text(page, encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    args = parser.parse_args()
    serve(lambda:assess(args.archive))

