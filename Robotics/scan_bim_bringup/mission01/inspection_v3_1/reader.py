import base64
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from plates import ROOT, OUT

sys.path.insert(0,str(ROOT/"src/scan_bim/pump_review"))
from automated import api, HOST, MODEL

PROMPT = """Read only the black text on the yellow rectangular equipment plate.
Transcribe the exact characters from left to right including the hyphen and leading zeros.
Return UNKNOWN if missing, multiple, cropped or ambiguous. Do not infer the number."""


def read(image, infer=api):
    schema = dict(type="object",properties={"text":dict(type="string")},required=["text"],additionalProperties=False)
    raw = infer("chat",dict(model=MODEL,stream=False,think=False,format=schema,
        options=dict(temperature=0,seed=42,num_ctx=4096,num_predict=3000),
        messages=[dict(role="user",content=PROMPT,images=[base64.b64encode(image).decode()])]))
    if raw.get("done") is not True or raw.get("done_reason") != "stop":
        raise RuntimeError("Incomplete transcription")
    text = json.loads(raw["message"]["content"])["text"].strip()
    return dict(raw=text, tag=text if re.fullmatch(r"P-[0-9]{2}",text) else None,
                seconds=raw["total_duration"]/1e9)


def serve(task):
    OUT.mkdir(exist_ok=True, parents=True)
    home = Path(os.getenv("VLM_HOME", ROOT / "weights/pump_vlm"))
    env = dict(os.environ, OLLAMA_MODELS=str(home/"models"), OLLAMA_HOST=HOST, OLLAMA_NO_CLOUD="1")
    proc = None
    with (OUT/"server.log").open("a") as log:
        try:
            try:
                api("tags")
            except OSError:
                proc = subprocess.Popen([str(home/"runtime/ollama.exe"),"serve"],env=env,
                    stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
                for _ in range(60):
                    if proc.poll() is not None:
                        raise RuntimeError("See server.log")
                    try:
                        api("tags")
                        break
                    except OSError:
                        time.sleep(.5)
            if "vision" not in api("show",dict(model=MODEL))["capabilities"]:
                raise RuntimeError("Missing local vision model")
            return task()
        finally:
            if proc is not None and proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=15)
