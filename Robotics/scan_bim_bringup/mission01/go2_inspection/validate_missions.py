"""Paired offline policy comparison with archived or explicitly simulated VLM outputs."""
from pathlib import Path
import hashlib
import io
import json
import zipfile
import numpy as np
from onboard import evaluate
from onboard_io import HERE, STATIONS, fusion, locate
from robust import passed

OUT = HERE.parents[4]/"outputs/vlm/robust_validation"


def compare(path, tagged):
    with zipfile.ZipFile(path) as z:
        prefix, = [name[:-10] for name in z.namelist() if name.endswith("scan_A.npz")]
        saved = json.loads(z.read(prefix+"decision.json")) if tagged else None
        rows,clouds = [],[]
        for i,k in enumerate(STATIONS):
            with np.load(io.BytesIO(z.read(prefix+k+".npz")),allow_pickle=False) as a:
                image,cloud,crop,base,cam = locate(a)
                stamp = int(a["d455_image_stamp_ns"])
                sha = hashlib.sha256(image.tobytes()).hexdigest()
                if saved:
                    r = saved["frames"][i]
                    if (str(a["episode"])!=saved["episode"] or str(a["station"])!=k or
                        r["sha"]!=sha or r["station"]!=k or stamp!=r["stamp"] or
                        not np.allclose(cam,r["camera"]) or not np.allclose(base,r["pedestal"])):
                        raise ValueError("Archived observation mismatch")
                    tag = r["tag"]
                else:
                    if crop is not None:
                        raise ValueError("Unexpected patch on negative control")
                    tag = None
                rows.append(dict(station=k, stamp=stamp, sha=sha, tag=tag,
                                 camera=cam.tolist(),pedestal=base.tolist()))
                clouds.append(cloud)
    if len(set(r["sha"] for r in rows))!=3 or not rows[0]["stamp"]<rows[1]["stamp"]<rows[2]["stamp"]:
        raise ValueError("Invalid views")
    answer = saved["vlm"] if saved else dict(dict.fromkeys(fusion.NAMES[1:],"VISIBLE"),
                                             action="COMPLETE",reason="Mock stress test")
    def frozen(*args):
        return dict(done=True,done_reason="stop",message=dict(content=json.dumps(answer)))
    old,new = [evaluate(path,[],rows,clouds,frozen,robust_mode=mode) for mode in (False,True)]
    if saved and any(old[k]!=saved[k] for k in ("geometry","tag_status","visual_disposition")):
        raise ValueError("Baseline failed to reproduce")
    return dict(archive=path.name, digest=hashlib.sha256(path.read_bytes()).hexdigest(),
                source="Archived VLM" if tagged else "Mock COMPLETE / no plate",
                original=old["visual_disposition"], updated=new["visual_disposition"],
                tag=new["tag_status"], parts=new["support"], formal_approval=False)


def main():
    source = Path.home()/"Downloads/Telegram Desktop"
    results = [compare(source/name,tagged) for name,tagged in
               [("onboard_20261222_024105.zip",True),("bypass_20261221_015443.zip",False)]]
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"validation.json").write_text(json.dumps(results,indent=2))
    page = """<!doctype html><meta charset=utf-8><title>Go2 | Fusion validation</title>
    <style>body{font:17px/1.5 system-ui;color:#183346;max-width:1080px;margin:4% auto}
    table{width:100%}th,td{text-align:left;padding:9px;border-bottom:1px solid #ccc}
    h2{color:#006e63}aside{background:#e8f2f5;padding:16px}</style>
    <h1>Go2 / Paired policy replay</h1><aside>Visual disposition only. No formal approval.
    The tagged run informed the rule. The untagged control uses a deliberately optimistic mock.
    These are dependent grid samples, not independent missions.</aside>"""
    for r in results:
        print(r["archive"],r["original"],r["updated"],r["tag"])
        page += f"""<h2>{r['original']} &rarr; {r['updated']}</h2>{r['archive']} &middot; {r['source']}
        <table><tr><th>Class<th>Original<th>Centered<th>Median<th>Pass count<th>Supported"""
        for k,m in r["parts"].items():
            print(k,round(m["median"],4),m["passes"])
            page += f"""<tr><td>{k}<td>{m['original']['shared']:.2%}<td>{m['centered']['shared']:.2%}
            <td>{m['median']:.2%}<td>{m['passes']}/64<td>{m['supported']}"""
        page += "</table>"
    (OUT/"index.html").write_text(page+'<p><a href="validation.json">Metrics</a></p>',encoding="utf8")


if __name__=="__main__":
    main()
