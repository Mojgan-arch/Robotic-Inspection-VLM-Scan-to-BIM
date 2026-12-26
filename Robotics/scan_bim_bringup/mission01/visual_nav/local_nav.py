"""On-host decision bridge for the isolated Ubuntu simulator."""
import argparse
import base64
import http.client
import json
from pathlib import Path
import subprocess
import time
from policy import MODEL, propose

HERE = Path(__file__).resolve().parent
DATA = Path("/media/tidop/Data/Robotic_VLM")

def api(endpoint, payload):
    conn = http.client.HTTPConnection("127.0.0.1", 11542, timeout=240)
    try:
        conn.request("POST", "/api/"+endpoint, json.dumps(payload),
                     {"Content-Type":"application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Ollama status {response.status}")
        return json.load(response)
    finally:
        conn.close()

def exchange(reader, writer, out, infer=api):
    index = 0
    confirmed = 0
    for line in reader:
        if line.startswith("STATUS ") and not line.startswith("STATUS step budget"):
            _, seq, action = line.split()
            if int(seq) != confirmed or index != confirmed+1:
                raise RuntimeError("Unexpected status")
            confirmed += 1
            print("Controller", seq, action, flush=True)
            continue
        if not line.startswith("FRAME "):
            print(line.rstrip(), flush=True)
            continue
        frame = json.loads(line[6:])
        if frame["seq"] != index or confirmed != index:
            raise RuntimeError("Unexpected frame")
        image = base64.b64decode(frame["image"], validate=True)
        (out/f"{index:03}.png").write_bytes(image)
        start = time.monotonic()
        answer = propose(infer, image, frame["context"])
        elapsed = time.monotonic()-start
        if elapsed >= 240:
            raise RuntimeError("Late inference")
        reply = dict(seq=index, answer=answer)
        record = dict(**reply, seconds=elapsed, context=frame["context"])
        (out/f"{index:03}.json").write_text(json.dumps(record, indent=2))
        print(index, answer, round(elapsed,2), "s", flush=True)
        writer.write(json.dumps(reply)+"\n")
        writer.flush()
        index += 1
    if not index or confirmed != index:
        raise RuntimeError("Incomplete simulation exchange")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["check","dry","live"])
    mode = parser.parse_args().mode
    if "vision" not in api("show", {"model":MODEL}).get("capabilities", []):
        raise RuntimeError("Vision unavailable")
    print("Local vision model ready", MODEL, flush=True)
    if mode == "check":
        return
    if not DATA.parent.is_mount() or not (DATA/"logs").is_dir():
        raise RuntimeError("Data disk unavailable")
    out = DATA/"logs"/time.strftime("nav_%Y%m%d_%H%M%S")
    out.mkdir()
    if mode == "live" and input("Isolated Gazebo only. Type SIM to move: ") != "SIM":
        return
    with subprocess.Popen(["bash",str(HERE/"lab.sh"),mode], text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
        try:
            exchange(child.stdout,child.stdin,out)
            if child.wait():
                raise RuntimeError("Lab process failed")
        finally:
            child.stdin.close()
            if child.poll() is None:
                child.terminate()

if __name__ == "__main__":
    main()

