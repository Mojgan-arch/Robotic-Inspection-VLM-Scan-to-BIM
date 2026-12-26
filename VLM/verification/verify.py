"""Offline inspection audit for the archived three-view episode."""
import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V = ROOT / "outputs/vlm"
RUN = "bypass_20261221_015443"
sys.path.insert(0, str(HERE.parent / "pump_review"))
import fusion


def digest(data):
    return hashlib.sha256(data).hexdigest()


def support(pixels, box):
    if not box or len(pixels) < 30:
        return None
    x, y = pixels.T
    l, t, r, b = box
    return float(((x >= l) & (x < r) & (y >= t) & (y < b)).mean())


def audit(source, regions):
    memory = json.loads((V / "spatial_memory/memory.json").read_bytes())
    if memory["run"] != RUN:
        raise ValueError("Wrong episode")
    images = {v["id"]: v for v in memory["views"]}
    clouds, pixels = [], []
    with zipfile.ZipFile(source) as archive:
        for i in "ABC":
            row = regions[i]
            png = (V / f"mission01/scan_{i}.png").read_bytes()
            if digest(png) != row["png"] or images[i]["sha256"] != row["png"]:
                raise ValueError("Review image mismatch")
            for ext in ("png", "npz"):
                if digest(archive.read(f"{RUN}/scan_{i}.{ext}")) != row[ext]:
                    raise ValueError("Archive mismatch")
            p, uv, _, _ = fusion.load(archive, i)
            clouds.append(fusion.align(p)[0])
            pixels.append(uv)
    points = np.vstack(clouds)
    views = np.repeat(np.arange(3), list(map(len, clouds)))
    labels = fusion.split(points)[0]
    _, ids, seen = fusion.pool(points, views, labels)
    baseline = json.loads((V / "inspection/inspection.json").read_bytes())["parts"]
    original = {p["name"]: p["supported"] for p in baseline}
    parts = {}
    for k, name in enumerate(fusion.NAMES[1:], 1):
        scores = [support(pixels[j][labels[views == j] == k], regions[i]["boxes"][name])
                  for j, i in enumerate("ABC")]
        cells = seen[ids == k]
        multi = float((cells.sum(1) >= 2).mean()) if len(cells) else 0.
        passed = multi >= .30 and sum(s is not None and s >= .60 for s in scores) >= 2
        parts[name] = dict(original=original[name], ratios=scores, cells=len(cells),
                           multi=multi, supported=passed)
    return parts


def decide(parts, folder, binding):
    names = set(fusion.NAMES[1:])
    if set(parts) != names or len(names) != 6:
        raise ValueError("Incomplete component set")
    file = folder / "reviews.json"
    records = json.loads(file.read_bytes()) if file.exists() else []
    if not isinstance(records, list):
        raise ValueError("Expected review list")
    accepted, veto = set(), set()
    for rec in records:
        proof = (folder / rec["file"]).resolve()
        kind = rec["kind"]
        key = "identity" if kind in ("registered_inventory", "readable_tag") else rec["part"]
        if (kind not in ("registered_inventory", "readable_tag", "component_review")
                or (kind == "component_review" and key not in names)
                or rec["episode"] != RUN or rec["binding"] != binding
                or not rec["reviewer"].strip() or not rec["association"].strip()
                or not proof.is_relative_to(folder.resolve()) or not proof.is_file()
                or not proof.stat().st_size or digest(proof.read_bytes()) != rec["sha256"]
                or type(rec["approved"]) is not bool):
            raise ValueError("Invalid or unbound review")
        if rec["asset"] != "Pump 01":
            veto.add("identity")
        (accepted if rec["approved"] else veto).add(key)
    accepted -= veto
    pending = sorted(names - accepted)
    supported = all(p["supported"] for p in parts.values())
    identity = "identity" in accepted
    return dict(all_supported=supported, identity_verified=identity, pending=pending,
                vetoes=sorted(veto), complete=supported and identity and not pending)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path.home() / "Downloads/Telegram Desktop" / (RUN + ".zip"))
    parser.add_argument("--evidence", type=Path, default=V / "verification/evidence")
    args = parser.parse_args()
    regions = json.loads((HERE / "regions.json").read_bytes())
    parts = audit(args.archive, regions)
    binding = digest(json.dumps([RUN, regions, parts], sort_keys=True).encode())
    gates = decide(parts, args.evidence, binding)
    out = V / "verification"
    out.mkdir(parents=True, exist_ok=True)
    data = dict(episode=RUN, target="Pump 01", binding=binding, parts=parts, **gates)
    (out / "audit.json").write_text(json.dumps(data, indent=2))
    render(out, regions, parts, gates)
    print(gates)


def render(out, regions, parts, gates):
    html = """<!doctype html><meta charset=utf-8><title>Inspection verification</title>
    <style>body{font:17px system-ui;background:#102335;color:#eef6fa;margin:4%}
    table{width:100%;text-align:left}td,th{padding:10px;border-bottom:1px solid #456}
    svg{width:33%} a{color:aquamarine}summary{cursor:pointer;padding:12px}</style>
    <h1>Pump 01 &middot; inspection target</h1>"""
    html += RUN + ' &nbsp; <a href="audit.json">Audit JSON</a>'
    for key in ("all_supported", "identity_verified", "complete"):
        html += f'<h3>{key.replace("_"," ").title()} &nbsp; {"PASS" if gates[key] else "OPEN"}</h3>'
    html += "Pending component approvals: " + (", ".join(gates["pending"]) or "none")
    html += "<p>Identity requires a reviewed readable tag or registered inventory link. No readable ID in A-C.</p>"
    html += "<table><tr><th>Component<th>Original<th>A<th>B<th>C<th>Multi-view cells (%)<th>Assisted review"
    for name, p in parts.items():
        html += f'<tr><td>{name}<td>{p["original"]}'
        html += "".join("<td>unscored" if s is None else f"<td>{s:.1%}" for s in p["ratios"])
        html += f'<td>{p["multi"]:.1%}<td>{p["supported"]}'
    html += "</table><p>Expand to check the visual regions. Containment measures consistency only.</p>"
    for name in parts:
        html += f"<details><summary>{name}</summary>"
        for i in "ABC":
            html += f'<svg viewBox="0 0 640 480"><image href="../mission01/scan_{i}.png" width="640" height="480"/>'
            box = regions[i]["boxes"][name]
            if box:
                x,y,r,b = box
                html += f'<rect x="{x}" y="{y}" width="{r-x}" height="{b-y}" stroke="cyan" fill="none" stroke-width="3"/>'
            html += "</svg>"
        html += "</details>"
    (out / "index.html").write_text(html, encoding="utf8")


if __name__ == "__main__":
    main()
