"""Use archived labels and assessment only for offline regression."""
import json
import tempfile
import zipfile
import zlib
from pathlib import Path
import numpy as np
import pilot
from assessment import assess


def replay(root):
    with zipfile.ZipFile(root/"onboard.zip") as z:
        for i in range(8):
            b=z.read(f"choice_{i:02}.png")
            rows=np.frombuffer(zlib.decompress(b[b.index(b"IDAT")+4:]),np.uint8).reshape(480,1921)
            assert not rows[:,0].any()
            assert pilot.low_texture(rows[:,1:].reshape(480,640,3)) == (i==7)
    name="onboard_20261222_024105"
    with zipfile.ZipFile(root/(name+".zip")) as z, tempfile.TemporaryDirectory() as t:
        saved=json.loads(z.read(name+"/decision.json"))
        def recorded(endpoint,body):
            assert body["model"]=="qwen3-vl:4b"
            return dict(done=True,done_reason="stop",message=dict(content=json.dumps(saved["vlm"])))
        for row in saved["frames"]:
            row["label"]=row["station"]
            file=row["station"]+".npz"
            (Path(t)/file).write_bytes(z.read(name+"/"+file))
        result=assess(Path(t),saved["frames"],recorded)
        print(result["identity"],result["coverage"])
        assert result["identity"]=="TAG_MATCH"


if __name__=="__main__":
    replay(Path.home()/"Downloads/Telegram Desktop")
