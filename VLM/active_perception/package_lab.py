"""Package an isolated lab experiment and display laptop calibration results."""
import html
import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from plates import OUT, build

HERE = Path(__file__).parent


def package():
    build()
    sdf = OUT/"hall_v07_tagged.sdf"
    world = ET.parse(sdf)
    assert len(world.findall(".//sensor[@type='camera']")) == 8
    assert len([m for m in world.findall(".//model") if m.get("name").startswith("asset_plate_")]) == 4
    with zipfile.ZipFile(OUT/"plate_lab.zip","w",zipfile.ZIP_DEFLATED) as z:
        for p in [sdf,HERE/"capture.py",HERE/"lab.sh",*sorted(HERE.glob("*.md"))]:
            z.writestr("plate_lab/"+p.name,p.read_bytes().replace(b"\r\n",b"\n"))
    with zipfile.ZipFile(OUT/"plate_lab.zip") as z:
        assert z.testzip() is None
    samples = json.loads((OUT/"synthetic.json").read_bytes())["rows"]
    assert len(samples)==6
    page = """<!doctype html><meta charset=utf-8><title>Plate reading | Laptop</title>
    <style>body{font:18px system-ui;max-width:980px;margin:4% auto;color:#183346}
    main{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px}
    article{padding:16px;background:#edf3f6}img{width:100%}b{color:#006d65}</style>
    <h1>Equipment plate reading</h1><p>Qwen3-VL 4B / Synthetic calibration only.
    No mission approval or Gazebo observation.</p><main>"""
    for i,r in enumerate(samples):
        page += f"""<article><img alt="Fixture {i}" src="sample{i}.png">
        <p>Expected {r['expected'] or 'blank'} &middot; Read <b>{html.escape(r['raw'])}</b></p>
        Match {r['correct']} &middot; {r['seconds']:.2f} s</article>"""
    (OUT/"index.html").write_text(page+"</main>",encoding="utf8")


if __name__ == "__main__":
    package()
