from pathlib import Path
import os, sys, json, subprocess, time, base64
from policy import MODEL, ACTIONS, propose

ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/"src/scan_bim/pump_review"))
from automated import HOST,api

def replay(out):
    for i in ("preflight","A","B","C"):
        path="navigation/preflight.png" if i=="preflight" else f"mission01/scan_{i}.png"
        image=(ROOT/"outputs/vlm"/path).read_bytes()
        context={"allowed":list(ACTIONS),"history":[],"mode":"offline, no ranges or motion"}
        answer=propose(api,image,context)
        print(i,answer,flush=True)
        (out/f"{i}.json").write_text(json.dumps(answer,indent=2))

def remote(out,host,live):
    import re
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*",host):
        raise ValueError("Use the lab hostname or IPv4 address only")
    shell="cd /home/tidop/projects/GitHub_Robotic_VLM/ros2_ws && bash src/scan_bim_bringup/mission01/visual_nav/lab.sh "
    cmd=["ssh","-T","-o","ServerAliveInterval=5","-o","ServerAliveCountMax=2","tidop@"+host,shell+("live" if live else "dry")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf-8") as link:
        try:
            seq=0
            for line in link.stdout:
                if not line.startswith("FRAME "):
                    print(line.rstrip(),flush=True)
                    continue
                request=json.loads(line[6:])
                if request["seq"]!=seq:
                    raise RuntimeError("Unexpected frame")
                image=base64.b64decode(request["image"],validate=True)
                (out/f"{seq:03}.png").write_bytes(image)
                context=request["context"]
                print("Camera",seq,context,flush=True)
                answer=propose(api,image,context)
                print("Decision",answer,flush=True)
                response=dict(seq=seq,answer=answer)
                (out/f"{seq:03}.json").write_text(json.dumps(dict(context=context,**response),indent=2))
                link.stdin.write(json.dumps(response)+"\n")
                link.stdin.flush()
                seq+=1
            if link.wait()!=0 or not seq:
                raise RuntimeError("Lab session failed")
        finally:
            link.stdin.close()
            if link.poll() is None:
                link.terminate()

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--lab")
    parser.add_argument("--gazebo",action="store_true")
    args=parser.parse_args()
    if args.gazebo and not args.lab:
        parser.error("--gazebo needs --lab")
    out=ROOT/"outputs/vlm/navigation"/time.strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True)
    print(out,flush=True)
    home=ROOT/"weights/pump_vlm"
    env=dict(os.environ,OLLAMA_MODELS=str(home/"models"),OLLAMA_HOST=HOST,OLLAMA_NO_CLOUD="1")
    with (out/"server.log").open("w") as log:
        proc=subprocess.Popen([str(home/"runtime/ollama.exe"),"serve"],env=env,
            stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(90):
                if proc.poll() is not None:
                    raise RuntimeError("Ollama startup failed")
                try:
                    api("tags")
                    break
                except OSError:
                    time.sleep(.5)
            if "vision" not in api("show",dict(model=MODEL))["capabilities"]:
                raise RuntimeError("Vision unavailable")
            if args.lab:
                remote(out,args.lab,args.gazebo)
            else:
                replay(out)
        finally:
            proc.terminate()
            proc.wait()

if __name__=="__main__":
    main()

