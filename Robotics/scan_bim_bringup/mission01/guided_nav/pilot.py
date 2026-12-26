"""Go2 in isolated Gazebo. Only a selected, rechecked local goal reaches drive()."""
import hashlib, json
import math
import sys
import time
from pathlib import Path
from queue import Queue
from threading import Thread
import numpy as np
from choices import Guide, beams, clearance, select, wrap, observe_decide
import bypass
from onboard_io import locate, consensus
from reader import read as ocr, api, MODEL
from plates import png

HERE = Path(__file__).resolve().parent


def stationary(fn,spin):
    results = Queue()
    def worker():
        try:
            results.put(fn())
        except Exception as exc:
            results.put(exc)
    Thread(target=worker,daemon=True).start()
    end = time.monotonic()+240
    while results.empty():
        spin(.05)
        if time.monotonic()>end:
            raise TimeoutError("Inference timeout")
    result = results.get()
    if isinstance(result,Exception):
        raise result
    return result


def navigate(dest,initial,route,draw,read,spin,stop,drive,capture,node,data,receive):
    from sensor_msgs.msg import Image
    from rclpy.qos import qos_profile_sensor_data
    guide = Guide(json.loads((HERE/"memory.json").read_bytes()))
    history, evidence = [], []
    best = -1.
    stuck = 0
    dry = sys.argv[1]=="dry"
    def snapshot():
        raw,_,stamp = read()
        p = bypass.projected(bypass.START,initial,raw)
        return p,stamp,beams(data["/scan"])
    def photo():
        key = "/d455/image"
        if node.count_publishers(key)!=1:
            raise RuntimeError("Unexpected RGB graph")
        data.pop(key,None)
        sub = node.create_subscription(Image,key,receive(key),qos_profile_sensor_data)
        try:
            for _ in range(50):
                spin(.08)
                if key not in data:
                    continue
                m = data[key]
                p,t,scan = snapshot()
                stamp = m.header.stamp
                if abs(t-stamp.sec*10**9-stamp.nanosec)>.35e9:
                    continue
                im = bypass.rgb(m)
                if m.header.frame_id!="d455_camera_link" or im.shape!=(480,640,3) or np.ptp(im)<5:
                    raise RuntimeError("Invalid D455 image")
                return p,t,scan,png(im)
            raise RuntimeError("Missing fresh camera frame")
        finally:
            node.destroy_subscription(sub)
    def finish(state):
        print(state,flush=True)
        (dest/"status.json").write_text(json.dumps(dict(state=state,history=history,evidence=evidence),indent=2))
    for step in range(48):
        stop()
        spin(.7)
        route.clear()
        if sum(h["action"]=="CHECK" for h in history)>=4:
            return finish("REINSPECT")
        def options(pose,scan):
            ctx = guide.options(pose,*scan,history)
            ctx["prior_reads"] = [r["tag"] for r in evidence]
            return ctx
        def hold():
            stop()
            spin(.7)
        result = observe_decide(photo,options,
            lambda im,ctx,log:stationary(lambda:select(im,ctx,api,log),spin),
            hold,dest/f"choice_{step:02}")
        if result is None:
            return finish("REINSPECT")
        pose,stamp,context,answer,stem,audit = result
        idx,_ = guide.nearest(pose[:2])
        progress = float(guide.s[idx])
        stuck = 0 if progress>best+.25 else stuck+1
        best = max(progress,best)
        if stuck>=8:
            return finish("NO_PROGRESS")
        action = answer["action"]
        option = context["options"][action]
        print("VLM",step,answer,flush=True)
        row = dict(action=action,outcome="pending")
        history.append(row)
        def record(outcome):
            row["outcome"]=outcome
            stem.with_suffix(".json").write_text(json.dumps(dict(audit,answer=answer,outcome=outcome),indent=2))
        record("selected")
        theta = pose[2]+math.radians(option.get("deg",0))
        length = option.get("metres",0.)
        goal = tuple(pose[k]+length*f(theta) for k,f in enumerate((math.cos,math.sin)))
        if length:
            route.append((action,*goal))
        for _ in range(10):
            spin(.06)
            draw(read()[0])
        if dry:
            return finish("DRY_NO_MOTION")
        if action=="STOP":
            return finish("REINSPECT" if evidence else "MODEL_STOP")
        now,t,current = snapshot()
        if t<=stamp or math.dist(now[:2],pose[:2])>.09 or abs(wrap(now[2]-pose[2]))>.10:
            raise RuntimeError("Stale decision pose")
        if action=="CHECK":
            label = f"check_{step:02}"
            row["xy"] = list(map(float,now[:2]))
            capture(label)
            with np.load(dest/(label+".npz"),allow_pickle=False) as a:
                try:
                    _,_,crop,base,camera = locate(a)
                except (ValueError,IndexError):
                    crop = None
            if crop is None:
                record("no attached plate")
                continue
            patch = png(crop)
            (dest/(label+"_plate.png")).write_bytes(patch)
            reply = stationary(lambda:ocr(patch),spin)
            (dest/(label+".json")).write_text(json.dumps(reply))
            record(reply["tag"] or "unreadable")
            evidence.append(dict(label=label,tag=reply["tag"],sha=hashlib.sha256(patch).hexdigest(),
                                 camera=camera.tolist(),pedestal=base.tolist()))
            verdict = consensus(evidence)
            (dest/"evidence.json").write_text(json.dumps(evidence,indent=2))
            print("Inspection",verdict,flush=True)
            if verdict!="REINSPECT":
                return finish(verdict)
            continue
        if length and clearance(*current,theta-now[2])<length+.90:
            record("path changed")
            continue
        try:
            if abs(wrap(theta-now[2]))>.10:
                drive(f"turn_{step}",now[:2],theta)
            if length:
                here,_,fresh = snapshot()
                distance = math.dist(here[:2],goal)
                bearing = math.atan2(goal[1]-here[1],goal[0]-here[0])
                if (math.dist(here[:2],pose[:2])>.22 or abs(wrap(bearing-here[2]))>.32
                        or clearance(*fresh,bearing-here[2])<distance+.80):
                    record("replan after turn")
                    continue
                drive(f"move_{step}",goal)
            record("executed")
        except bypass.PathBlocked:
            record("obstacle")
    finish("STEP_LIMIT")


if __name__=="__main__":
    if sys.argv[1:] not in (["dry"],["live"]):
        raise SystemExit("Use dry or live")
    if "vision" not in api("show",dict(model=MODEL))["capabilities"]:
        raise SystemExit("Vision model unavailable")
    if sys.argv[1]=="live" and input("Fresh isolated Gazebo only. Type SIM to start navigation: ")!="SIM":
        raise SystemExit("Cancelled")
    bypass.main(inspection=True,navigator=navigate)
