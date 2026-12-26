"""Local, image-only inference. Run from repository root."""
import base64, json, os, subprocess, time, urllib.request, html
from pathlib import Path

ROOT = Path("outputs/vlm/mission01")
OUT = ROOT / "qwen3_vl"
MODEL = "qwen3-vl:4b"
HOST = "127.0.0.1:11542"
PROMPT = """Inspect this simulated industrial scene. Identify the main foreground machine,
then ground its individually visible parts. Ignore distant equipment. Use visible connections, mounting and geometry to determine the machine type.
Never infer hidden internals, ID or condition. Use unknown if unclear.
Return one JSON object with machine (string), evidence (short English string),
parts (array of up to 7 objects with name, evidence, and bbox_2d).
Each bbox_2d is [left,top,right,bottom] in 0 to 1000 normalized image coordinates.
Give tight boxes for individual visible parts. Omit unsupported parts."""

def api(endpoint, body=None):
    data = None if body is None else json.dumps(body).encode()
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with client.open("http://"+HOST+"/api/"+endpoint,data,timeout=240) as r:
        return json.load(r)

def infer(image):
    payload = dict(model=MODEL,stream=False,think=True,format="json",
        options=dict(temperature=.4,num_ctx=8192,num_predict=6144,seed=42),
        messages=[dict(role="user",content=PROMPT,images=[base64.b64encode(image).decode()])])
    return api("chat",payload)

def validate(result):
    if not isinstance(result["evidence"],str) or not isinstance(result["machine"],str) or not isinstance(result["parts"],list):
        raise ValueError("Malformed detection")
    for item in result["parts"]:
        x,y,X,Y = item["bbox_2d"]
        if not (0<=x<X<=1000 and 0<=y<Y<=1000 and isinstance(item["name"],str) and isinstance(item["evidence"],str)):
            raise ValueError(item)
    return result

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    home = Path(os.getenv("VLM_HOME",Path.cwd()/"weights/pump_vlm"))
    env = dict(os.environ,OLLAMA_MODELS=str(home/"models"),OLLAMA_HOST=HOST,OLLAMA_NO_CLOUD="1")
    with (OUT/"server.log").open("w") as log:
        proc = subprocess.Popen([str(home/"runtime/ollama.exe"),"serve"],env=env,
            stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(60):
                if proc.poll() is not None:
                    raise RuntimeError("Check server.log and local port")
                try:
                    api("tags")
                    break
                except OSError:
                    time.sleep(.5)
            if "vision" not in api("show",dict(model=MODEL))["capabilities"]:
                raise RuntimeError("Vision unavailable")
            results = {}
            for view in "ABC":
                raw = infer((ROOT/f"scan_{view}.png").read_bytes())
                raw["message"].pop("thinking",None)
                (OUT/f"{view}.json").write_text(json.dumps(raw,indent=2))
                print(view,raw["message"]["content"],flush=True)
                results[view] = validate(json.loads(raw["message"]["content"]))
            (OUT/"detections.json").write_text(json.dumps(dict(model=MODEL,prompt=PROMPT,views=results),indent=2))
        finally:
            proc.terminate()
            proc.wait()

if __name__=="__main__":
    main()
    from render_local import report
    report(ROOT)

